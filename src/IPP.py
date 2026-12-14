"""IPP coding: video codec with I-frames and P-frames (P-frames predicted from the previous reconstructed frame)."""

# Step 1 (skeleton): the sequence is divided in GOPs of -G frames. The
# first frame of each GOP is an I-frame and the rest are P-frames, but
# P-frames are still encoded as I-frames (without prediction).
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

class CoDec(EVC.CoDec):

    def __init__(self, args):
        super().__init__(args)
        self.transform_codec = transform.CoDec(args)  # 2D codec used for each frame
        self.encoded_prefix = args.encoded
        self.manifest_fn = EVC.manifest_name(self.encoded_prefix, "IPP")

    @staticmethod
    def frame_type(i, GOP_size):
        """Type of frame i: I for the first frame of each GOP, P for the rest."""
        return "I" if i % GOP_size == 0 else "P"

    def encode(self):
        N, G = self.args.number_of_frames, self.args.GOP_size
        for option, value in (("-N", N), ("-G", G)):
            if not isinstance(value, int) or value <= 0:
                raise EVC.Error(f"{option} must be a positive integer (current value: {value})")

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

        frame_types = ""
        for i in range(N):
            frame_types += self.frame_type(i, G)
            # Step 1: I-frames and P-frames are encoded in the same way.
            self.transform_codec.encode_fn(EVC.frame_name(in_prefix, i) + ".png",
                                           EVC.frame_name(self.encoded_prefix, i))

        total_bytes, BPP = EVC.sequence_rate(self.encoded_prefix, N, self.height, self.width)
        EVC.write_manifest(self.manifest_fn, {
            "N_frames": N,
            "height": self.height,
            "width": self.width,
            "transform": self.args.transform,
            "file_extension": self.transform_codec.file_extension,
            "GOP_size": G,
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
                                                    "file_extension", "frame_types"), "IPP.py")
        if info["transform"] != self.args.transform:
            raise EVC.Error(f"The sequence was encoded with -T {info['transform']}, but -T {self.args.transform} is being used to decode it")
        if info["file_extension"] != self.transform_codec.file_extension:
            raise EVC.Error(f"The sequence was encoded with an entropy codec that generates \"{info['file_extension']}\" files, but the selected one generates \"{self.transform_codec.file_extension}\"")

        decoded_prefix = os.path.splitext(self.args.decoded)[0]
        EVC.remove_frame_files(decoded_prefix)
        for i, frame_type in enumerate(info["frame_types"]):
            # Step 1: I-frames and P-frames are decoded in the same way.
            self.transform_codec.decode_fn(EVC.frame_name(self.encoded_prefix, i),
                                           EVC.frame_name(decoded_prefix, i) + ".png")

        # Used by video_coding.CoDec.bye() to compute the BPP and the RMSE.
        self.N_frames = int(info["N_frames"])
        self.height, self.width = int(info["height"]), int(info["width"])
        self.decoded_prefix = decoded_prefix
        self.original_prefix = info.get("original")

if __name__ == "__main__":
    try:
        main.main(parser.parser, logging, CoDec)
    except EVC.Error as e:
        logging.error(e)
        sys.exit(1)
