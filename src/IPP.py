"""IPP coding: video codec with I-frames and P-frames (P-frames predicted from the previous reconstructed frame)."""

# The sequence is divided in GOPs of -G frames. The first frame of each
# GOP is an I-frame and the rest are P-frames.
#
# Files (the same conventions as III, see video_coding.py):
#   encode: <-o>_NNNN.png -> <-e>_NNNN* (code-stream of each frame)
#                         -> <-e>_IPP.txt (manifest)
#   decode: <-e>_NNNN* -> <-d without extension>_NNNN.png

import importlib
import logging
import os
import sys

import imageio.v3 as iio
import numpy as np

import main
import parser
import video_coding as EVC

DEFAULT_GOP_SIZE = 16

for p in (parser.parser_encode, parser.parser_decode):
    p.add_argument("-T", "--transform", type=str, default=EVC.DEFAULT_TRANSFORM,
                   help=f"2D-transform (default: {EVC.DEFAULT_TRANSFORM})")
    p.add_argument("-N", "--number_of_frames", type=parser.int_or_str, default=EVC.N_FRAMES,
                   help=f"Number of images to encode (default: {EVC.N_FRAMES}). The decoder decodes all the frames of the manifest")
    p.add_argument("-G", "--GOP_size", type=parser.int_or_str, default=DEFAULT_GOP_SIZE,
                   help=f"GOP size: the first frame of each GOP is an I-frame and the rest are P-frames (default: {DEFAULT_GOP_SIZE}). -G 1 uses only I-frames. The decoder reads it from the manifest")

args = parser.parser.parse_known_args()[0]
try:
    transform = importlib.import_module(args.transform)
except ModuleNotFoundError as e:
    if e.name == args.transform:
        sys.exit(f"Error: could not find '{args.transform}.py' in the same directory as IPP.py")
    raise

parser.parser_encode.set_defaults(original=EVC.ORIGINAL_PREFIX)
for action in parser.parser_encode._actions + parser.parser_decode._actions:
    if action.dest == "original":
        action.help = f"Prefix of the input sequence of PNG images (default: {EVC.ORIGINAL_PREFIX}). Image i is <prefix>_%%0{EVC.FRAME_DIGITS}d.png"
    elif action.dest == "encoded":
        action.help = f"Prefix of the code-stream (default: {EVC.ENCODED_PREFIX}). The files of frame i start with <prefix>_%%0{EVC.FRAME_DIGITS}d"
    elif action.dest == "decoded":
        action.help = f"Prefix of the decoded images (default: {EVC.DECODED_PREFIX}). Frame i is <prefix>_%%0{EVC.FRAME_DIGITS}d.png"

RESIDUE_OFFSET = 128  # the 2D codecs expect images centered at 128

class FrameCoDec(transform.CoDec):
    """The 2D codec selected with -T, but working with images in memory.

    The 2D codecs write their output clipped to [0, 255] and truncated to
    8 bits, which is not valid for a residue. Therefore, the output of the
    inverse color transform (to_RGB) is also kept: the 2D codecs add their
    offset to it in-place, so it is the decoded image, before the decoding
    filter (-f), the clipping and the truncation."""

    def __init__(self, args):
        super().__init__(args)
        to_RGB = transform.to_RGB
        def to_RGB_and_keep(img):
            self.unclipped_img = y = to_RGB(img)
            if getattr(self, "single_image", False):  # 2D-DWT -j single adds the offset to a copy
                self.unclipped_img = y + RESIDUE_OFFSET
            return y
        transform.to_RGB = to_RGB_and_keep
        if hasattr(transform, "calculate_J"):  # 2D-MDCT: it needs the decoded image in a file
            transform.calculate_J = lambda *args: None

    def read_img(self, fn):
        return super().encode_read_fn(fn)

    def quantize_decom(self, decom, fn):
        """The codecs that call this method store the indexes with 8 bits. The
        residue has twice the range of an image: without saturation, the
        largest indexes would wrap around (from 128 to -128, for example)."""
        # shortcut: a scene cut with -q < 16 can spoil a P-frame (the next ones recover), upgrade to adaptive I-frames (step 5)
        k = super().quantize_decom(decom, fn)
        return np.clip(k, -self.offset, 255 - self.offset) if self.is_residue else k

    # File input/output of the 2D codec, replaced by memory.
    def encode_read_fn(self, fn):
        return self.input_img

    def decode_write_fn(self, img, fn):
        self.output_img = img
        return 0

DEFAULT_BLOCK_SIZE = 16
DEFAULT_SEARCH_RANGE = 8

for p in (parser.parser_encode, parser.parser_decode):
    p.add_argument("-M", "--MC_block_size", type=parser.int_or_str, default=DEFAULT_BLOCK_SIZE,
                   help=f"Block size for the motion compensation (default: {DEFAULT_BLOCK_SIZE}). The decoder reads it from the manifest")
    p.add_argument("-S", "--search_range", type=parser.int_or_str, default=DEFAULT_SEARCH_RANGE,
                   help=f"The motion vectors are searched in [-S, S] pixels (default: {DEFAULT_SEARCH_RANGE}, maximum: 127). -S 0 disables the motion compensation. The decoder reads it from the manifest")

def pad(img, S):
    """Replicate the borders, because the vectors can point outside the image."""
    return np.pad(img, ((S, S), (S, S), (0, 0)), mode="edge")

def estimate_motion(img, reference, M, S):
    """Full search block matching. For each block of MxM pixels of <img>,
    returns the displacement (dy, dx) of the most similar block of
    <reference> (minimum SAD of the luminance)."""
    luma = np.array([1, 2, 1])  # 4 times the Y of YCoCg, to use integers
    x, ref = img @ luma, pad(reference, S) @ luma
    height, width = x.shape
    rows, cols = np.arange(0, height, M), np.arange(0, width, M)
    best_SAD = np.full((len(rows), len(cols)), np.iinfo(np.int64).max)
    vectors = np.zeros((len(rows), len(cols), 2), dtype=np.int8)
    # From the shortest vector to the longest one: in a tie, the shortest wins.
    candidates = [(dy, dx) for dy in range(-S, S + 1) for dx in range(-S, S + 1)]
    for dy, dx in sorted(candidates, key=lambda v: v[0]**2 + v[1]**2):
        # The same displacement for all the blocks at the same time.
        error = np.abs(x - ref[S + dy:S + dy + height, S + dx:S + dx + width])
        SAD = np.add.reduceat(np.add.reduceat(error, rows, axis=0), cols, axis=1)
        better = SAD < best_SAD
        best_SAD[better] = SAD[better]
        vectors[better] = dy, dx
    return vectors

def compensate_motion(reference, vectors, M, S):
    """Prediction of a frame: each block is copied from <reference>,
    displaced by its vector (the same one for the three components)."""
    height, width = reference.shape[:2]
    # The vector of each pixel is the vector of its block.
    v = vectors.astype(int).repeat(M, axis=0).repeat(M, axis=1)[:height, :width]
    y, x = np.indices((height, width))
    return pad(reference, S)[S + y + v[..., 0], S + x + v[..., 1]]

import SCAAC  # entropy codec of VCF, used for the vectors

MV_SUFFIX = "_mv"  # the vectors of a GOP are in <-e>_NNNN_mv.scaac, where NNNN is its I-frame

class CoDec(EVC.CoDec):

    def __init__(self, args):
        super().__init__(args)
        self.transform_codec = FrameCoDec(args)  # 2D codec used for each frame
        self.vector_codec = SCAAC.CoDec(args)
        self.encoded_prefix = args.encoded
        self.manifest_fn = EVC.manifest_name(self.encoded_prefix, "IPP")

    @staticmethod
    def frame_type(i, GOP_size):
        """Type of frame i: I for the first frame of each GOP, P for the rest."""
        return "I" if i % GOP_size == 0 else "P"

    def write_vectors(self, GOP_fn, vectors):
        """Code together the vectors of all the P-frames of a GOP (a list), as an
        image with two components (dy and dx) and the frames one below another."""
        img = (np.concatenate(vectors).astype(int) + 128).astype(np.uint8)
        self.vector_codec.encode_write_fn(self.vector_codec.compress(img), GOP_fn + MV_SUFFIX)

    def read_vectors(self, GOP_fn):
        """Vectors of the P-frames of a GOP: array [frame, row, column, component]."""
        img = self.vector_codec.decompress(self.vector_codec.decode_read_fn(GOP_fn + MV_SUFFIX))
        rows = len(range(0, self.height, self.MC_block_size))
        return (img.astype(int) - 128).reshape(-1, rows, *img.shape[1:])

    def reconstruct(self, frame_type, encoded_fn, prediction):
        """Decode a frame. Used by the encoder and by the decoder, so both have
        the same references (closed loop). Returns the reference for the next
        frame (never filtered, because the encoder does not know -f) and the
        image to show."""
        codec = self.transform_codec
        codec.decode_fn(encoded_fn, encoded_fn)
        y = codec.unclipped_img
        if y.shape != codec.output_img.shape:  # 2D-MDCT and 2D-DWT remove the padding after to_RGB
            height, width = codec.output_img.shape[:2]
            y = codec.remove_padding(y) if hasattr(codec, "remove_padding") else y[:height, :width]
        if frame_type == "I":
            return np.clip(y, 0, 255).astype(np.uint8), codec.output_img
        y = np.clip(np.rint(y - RESIDUE_OFFSET + prediction), 0, 255).astype(np.uint8)
        return y, np.clip(codec.filter(y), 0, 255).astype(np.uint8)

    def encode(self):
        N, G = self.args.number_of_frames, self.args.GOP_size
        M, S = self.args.MC_block_size, self.args.search_range
        for option, value in (("-N", N), ("-G", G), ("-M", M)):
            if not isinstance(value, int) or value <= 0:
                raise EVC.Error(f"{option} must be a positive integer (current value: {value})")
        if not isinstance(S, int) or not 0 <= S <= 127:
            raise EVC.Error(f"-S must be an integer between 0 and 127 (current value: {S})")
        self.MC_block_size, self.search_range = M, S

        # The input images must be numbered 0000, 0001, ... without gaps.
        in_prefix = EVC.sequence_prefix(self.args.original)
        indexes = EVC.list_sequence_images(in_prefix)
        N_available = next((i for i, j in enumerate(indexes) if i != j), len(indexes))
        if N_available == 0:
            raise EVC.Error(f"{EVC.frame_name(in_prefix, 0)}.png not found")
        if N > N_available:
            logging.warning(f"The input sequence has only {N_available} consecutive images (requested {N})")
            N = N_available

        EVC.remove_frame_files(self.encoded_prefix)  # avoid mixing them with the files of previous runs
        self.height, self.width = iio.imread(EVC.frame_name(in_prefix, 0) + ".png").shape[:2]

        frame_types = "".join(self.frame_type(i, G) for i in range(N))
        reference = prediction = None
        for i, frame_type in enumerate(frame_types):
            next_is_P = frame_types[i + 1:i + 2] == "P"
            original_fn = EVC.frame_name(in_prefix, i) + ".png"
            encoded_fn = EVC.frame_name(self.encoded_prefix, i)
            img = self.transform_codec.read_img(original_fn)
            if img.shape[:2] != (self.height, self.width):
                raise EVC.Error(f"{original_fn} has dimensions {img.shape[:2]} but the first image has {(self.height, self.width)}")
            if frame_type == "I":
                GOP_fn, vectors = encoded_fn, []
            else:
                prediction = reference
                if S > 0:
                    vectors.append(estimate_motion(img, reference, M, S))
                    prediction = compensate_motion(reference, vectors[-1], M, S)
                    if not next_is_P:  # end of the GOP
                        self.write_vectors(GOP_fn, vectors)
                img = img.astype(np.int16) - prediction + RESIDUE_OFFSET
            self.transform_codec.input_img = img
            self.transform_codec.is_residue = frame_type == "P"
            self.transform_codec.encode_fn(original_fn, encoded_fn)
            if next_is_P:  # this frame is the reference of the next one
                reference, _ = self.reconstruct(frame_type, encoded_fn, prediction)

        total_bytes, BPP = EVC.sequence_rate(self.encoded_prefix, N, self.height, self.width)
        EVC.write_manifest(self.manifest_fn, {
            "N_frames": N,
            "height": self.height,
            "width": self.width,
            "transform": self.args.transform,
            "file_extension": self.transform_codec.file_extension,
            "GOP_size": G,
            "MC_block_size": M,
            "search_range": S,
            "frame_types": frame_types,
            "original": in_prefix,
            "total_output_bytes": total_bytes,
            "BPP": BPP,
            "command": " ".join(sys.argv[1:]),
        })
        logging.info(f"Encoded {N} frames ({frame_types}) into {total_bytes} bytes ({BPP} bits/pixel)")
        return total_bytes

    def decode(self):
        info = EVC.read_manifest(self.manifest_fn, ("N_frames", "height", "width", "transform",
                                                    "file_extension", "frame_types",
                                                    "MC_block_size", "search_range"), "IPP.py")
        if info["transform"] != self.args.transform:
            raise EVC.Error(f"The sequence was encoded with -T {info['transform']}, but -T {self.args.transform} is being used to decode it")
        if info["file_extension"] != self.transform_codec.file_extension:
            raise EVC.Error(f"The sequence was encoded with an entropy codec that generates \"{info['file_extension']}\" files, but the selected one generates \"{self.transform_codec.file_extension}\"")

        decoded_prefix = os.path.splitext(self.args.decoded)[0]
        EVC.remove_frame_files(decoded_prefix)
        self.height, self.width = int(info["height"]), int(info["width"])
        self.MC_block_size, self.search_range = int(info["MC_block_size"]), int(info["search_range"])
        M, S = self.MC_block_size, self.search_range
        reference = prediction = None
        for i, frame_type in enumerate(info["frame_types"]):
            encoded_fn = EVC.frame_name(self.encoded_prefix, i)
            if frame_type == "I":
                GOP_start = i
            else:
                prediction = reference
                if S > 0:
                    if i == GOP_start + 1:
                        vectors = self.read_vectors(EVC.frame_name(self.encoded_prefix, GOP_start))
                    prediction = compensate_motion(reference, vectors[i - GOP_start - 1], M, S)
            reference, img = self.reconstruct(frame_type, encoded_fn, prediction)
            iio.imwrite(EVC.frame_name(decoded_prefix, i) + ".png", img)

        # Used by video_coding.CoDec.bye() to compute the BPP and the RMSE.
        self.N_frames = int(info["N_frames"])
        self.decoded_prefix = decoded_prefix
        self.original_prefix = info.get("original")

if __name__ == "__main__":
    try:
        main.main(parser.parser, logging, CoDec)
    except EVC.Error as e:
        logging.error(e)
        sys.exit(1)
