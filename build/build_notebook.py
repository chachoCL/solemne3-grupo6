"""Construye notebooks/Cuaderno1_BankMarketing_G6.ipynb desde build/cuaderno_src.txt y lo ejecuta."""
import re, sys
from pathlib import Path
import nbformat
from nbconvert.preprocessors import ExecutePreprocessor

root = Path(__file__).resolve().parent.parent
src = (root / "build" / "cuaderno_src.txt").read_text()
parts = re.split(r"^#%% (md|code)\n", src, flags=re.M)[1:]
nb = nbformat.v4.new_notebook()
for kind, body in zip(parts[::2], parts[1::2]):
    body = body.rstrip("\n")
    nb.cells.append(nbformat.v4.new_markdown_cell(body) if kind == "md" else nbformat.v4.new_code_cell(body))
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
out = root / "notebooks" / "Cuaderno1_BankMarketing_G6.ipynb"
out.parent.mkdir(exist_ok=True)
ExecutePreprocessor(timeout=1800, kernel_name="python3").preprocess(nb, {"metadata": {"path": str(out.parent)}})
nbformat.write(nb, out)
# índice: número de celda (posición 1..N en el cuaderno) -> primera línea
for i, c in enumerate(nb.cells, 1):
    first = c.source.splitlines()[0][:70] if c.source else ""
    print(f"celda {i:2d} [{c.cell_type[:4]}] {first}")
