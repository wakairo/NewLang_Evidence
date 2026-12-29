"""Check the common 64-bit index model using the installed Z3 library."""
import ctypes
import ctypes.util
import pathlib


def main():
    lib = ctypes.CDLL(ctypes.util.find_library("z3"))
    lib.Z3_mk_config.restype = ctypes.c_void_p
    lib.Z3_mk_context.argtypes = [ctypes.c_void_p]
    lib.Z3_mk_context.restype = ctypes.c_void_p
    lib.Z3_del_config.argtypes = [ctypes.c_void_p]
    lib.Z3_del_context.argtypes = [ctypes.c_void_p]
    lib.Z3_eval_smtlib2_string.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
    lib.Z3_eval_smtlib2_string.restype = ctypes.c_char_p
    config = lib.Z3_mk_config()
    context = lib.Z3_mk_context(config)
    lib.Z3_del_config(config)
    try:
        model = pathlib.Path(__file__).with_name("bounds.smt2").read_bytes()
        result = lib.Z3_eval_smtlib2_string(context, model).decode()
    finally:
        lib.Z3_del_context(context)
    observed = result.split()
    assert observed == ["unsat", "sat", "sat"], result
    for label, outcome in zip(("unchanged facts", "return upper changed", "preservation unknown"), observed):
        print(f"{label}: {outcome}")


if __name__ == "__main__":
    main()
