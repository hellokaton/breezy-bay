"""Compile the browser host from the actual Blood foreign-function declarations."""
from pathlib import Path
import re
import textwrap

from pscript import py2js

ROOT = Path(__file__).resolve().parents[1]
IMPORT = re.compile(r'fn\s+\w+\(([^)]*)\)\s*(?:->\s*(\w+))?\s*=\s*"(gl_\w+)"')


def generate():
    source = (ROOT / "src/browser.blood").read_text()
    wrappers = []
    for signature, result, symbol in IMPORT.findall(source):
        method = symbol.split("_")[1]
        flat, args = [], []
        for param in filter(None, signature.split(",")):
            name, kind = [item.strip() for item in param.split(":")]
            flat.append(name)
            if kind == "[u8]":
                flat.append(name+"_n")
                args.append(f"utf8({name},{name}_n)")
            elif kind in ("[f32]", "[u32]"):
                flat.append(name+"_n")
                cls = "Float32Array" if kind == "[f32]" else "Uint32Array"
                args.append(f"{cls}(runtime.surface.memory.buffer,{name},{name}_n)")
            elif name.startswith("h_"):
                args.append(f"handles[{name}]")
            else:
                args.append(name)
        call = f"gl.{method}({', '.join(args)})"
        statement = f"return remember({call})" if result == "u32" else "return " + call
        if method in ("compileShader", "linkProgram"):
            item = "Shader" if method == "compileShader" else "Program"
            status = "COMPILE_STATUS" if item == "Shader" else "LINK_STATUS"
            statement = (
                f"{call}\n"
                f"if not gl.get{item}Parameter({args[0]}, gl.{status}):\n"
                f"    raise RuntimeError(gl.get{item}InfoLog({args[0]}))"
            )
        wrappers.append(f"def {symbol}({', '.join(flat)}):\n" +
                        textwrap.indent(statement, "    ") + f"\nenv.{symbol} = {symbol}")
    assert wrappers, "No graphics imports found"
    host = (ROOT / "tools/window.py").read_text()
    program = host.replace("    bind_graphics()", textwrap.indent("\n".join(wrappers), "    "))
    return str(py2js(program, inline_stdlib=True, docstrings=False))


if __name__ == "__main__":
    print(generate())
