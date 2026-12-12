"""Execute the deliverable with this Python environment and export offline HTML."""

from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import re
import sys

import nbformat
from nbclient import NotebookClient
from nbconvert import HTMLExporter


def main():
    root = Path(__file__).resolve().parents[1]
    path = root / "PA_S1_Afisha.ipynb"
    notebook = nbformat.read(path, as_version=4)
    with TemporaryDirectory(prefix="pa-s1-") as temporary:
        work = Path(temporary)
        kernel = work / "kernels" / "pa-s1"
        kernel.mkdir(parents=True)
        (kernel / "kernel.json").write_text(
            json.dumps({
                "argv": [sys.executable, "-m", "ipykernel_launcher", "-f", "{connection_file}"],
                "display_name": "PA-S1", "language": "python",
            }), encoding="utf-8",
        )
        # base_prefix also covers installations using --system-site-packages.
        search_paths = [str(work), str(Path(sys.base_prefix) / "share" / "jupyter")]
        if os.environ.get("JUPYTER_PATH"):
            search_paths.append(os.environ["JUPYTER_PATH"])
        os.environ["JUPYTER_PATH"] = os.pathsep.join(search_paths)
        for variable, directory in [
            ("JUPYTER_RUNTIME_DIR", "runtime"), ("IPYTHONDIR", "ipython"),
            ("MPLCONFIGDIR", "matplotlib"),
        ]:
            os.environ[variable] = str(work / directory)
        client = NotebookClient(
            notebook, timeout=240, kernel_name="pa-s1",
            resources={"metadata": {"path": str(root)}},
        )
        client.execute()
        nbformat.validate(notebook)
        nbformat.write(notebook, path)
        exporter = HTMLExporter(exclude_input_prompt=True, exclude_output_prompt=True)
        body, _ = exporter.from_notebook_node(notebook)
        # All outputs are static. Keep the reading copy independent of CDNs.
        body = re.sub(r"<script\b[^>]*>.*?</script>", "", body, flags=re.DOTALL | re.IGNORECASE)
        (root / "PA_S1_Afisha.html").write_text(body, encoding="utf-8")
    code_cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    assert all(cell.execution_count is not None for cell in code_cells)
    assert not any(output.output_type == "error" for cell in code_cells for output in cell.outputs)
    print(f"OK: {len(code_cells)} code cells executed; notebook and HTML saved.")


if __name__ == "__main__":
    main()
