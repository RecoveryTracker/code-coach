# Third-party notices

Code Coach includes the open-source software listed below. Each is used under its
own license, named here. The full license texts are in each package's own
distribution (`web/node_modules/<package>/LICENSE`, and the `*.dist-info` folders
of the Python environment); a packaged release must include those texts alongside
this file.

Development-only tools (TypeScript, Vite, esbuild, type definitions, ruff, mypy) are
not shipped to users and are not listed. PostgreSQL, used by Case files, is not
bundled: the person installs it themselves (PostgreSQL License).

## Web app (shipped in the browser bundle)

| Package | Version | License |
|---|---|---|
| dompurify | 3.2.7 | (MPL-2.0 OR Apache-2.0) |
| marked | 14.0.0 | MIT |
| monaco-editor | 0.55.1 | MIT |
| @monaco-editor/loader | 1.7.0 | MIT |
| @monaco-editor/react | 4.7.0 | MIT |
| react | 19.2.7 | MIT |
| react-dom | 19.2.7 | MIT |
| scheduler | 0.27.0 | MIT |
| state-local | 1.0.7 | MIT |
| @types/trusted-types | 2.0.7 | MIT |

## Server (Python)

| Package | Version | License |
|---|---|---|
| annotated-doc | 0.0.7 | MIT |
| annotated-types | 0.8.0 | MIT |
| anyio | 4.16.0 | MIT |
| click | 8.5.1 | BSD-3-Clause |
| fastapi | 0.168.0 | MIT |
| h11 | 0.16.0 | MIT |
| httptools | 0.9.0 | MIT |
| idna | 3.22 | BSD-3-Clause |
| opentelemetry-api | 1.46.1 | Apache-2.0 |
| pydantic | 2.14.4 | MIT |
| pydantic_core | 2.50.5 | MIT |
| python-dotenv | 1.2.4 | BSD-3-Clause |
| PyYAML | 6.0.4 | MIT |
| starlette | 1.10.0 | BSD-3-Clause |
| typing_extensions | 4.16.0 | PSF-2.0 |
| typing-inspection | 0.4.5 | MIT |
| uvicorn | 0.56.0 | BSD-3-Clause |
| uvloop | 0.24.0 | Apache-2.0 |
| watchfiles | 1.3.0 | MIT |
| websockets | 17.4 | BSD-3-Clause |

Regenerate this list whenever `requirements.txt` or `web/package.json` changes.
