# Packaging (owner: Muhammad Umair Ashraf)

PyInstaller one-folder build of the application (D-02), first needed in Milestone 3.

| Path | Purpose |
| --- | --- |
| `CardioSight.spec` | PyInstaller spec, committed |

- Build output goes to `build/` and `dist/` at the repository root; both are gitignored.
- The `.onnx` model is copied in from `weights/` at build time and never committed.
- Installer target platforms are open decision O-02.
