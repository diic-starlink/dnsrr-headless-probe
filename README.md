# Selenium Headless Probe

This is a headless probe to execute the measurements on https://dns.diic-hpi.org.

Execution via:

```bash
./run-measurement.sh
```

Dependencies:
- `podman` or `docker` (change in `run-measurement.sh` to liking, or pass `--engine=docker`)

## Browser randomization

Each run picks a random browser (**Firefox** or **Chrome**) and a random major
version out of the latest 10 releases. The current stable version is looked up
from Mozilla's product-details and Chrome for Testing. Selenium Manager then
downloads that exact browser build plus a matching driver. Downloads are cached
in `./cache`, so a version is only fetched once.

Safari is not supported because it only runs on macOS.

Override the choice via environment variables:

| Variable           | Default  | Meaning                                   |
|--------------------|----------|-------------------------------------------|
| `BROWSER`          | random   | `firefox` or `chrome`                     |
| `BROWSER_VERSION`  | random   | Major version, e.g. `150` (or `stable`)   |
| `BROWSER_VERSIONS` | `10`     | How many recent major versions to pick from |
| `RANDOM_SEED`      | unseeded | Makes the random pick reproducible        |

```bash
BROWSER=chrome BROWSER_VERSION=152 ./run-measurement.sh
```

Every run appends a line to `output/runs.jsonl` with the chosen browser, the
version that actually ran, its User-Agent and the result.

The image is `linux/amd64` only (Chrome for Testing has no Linux ARM builds);
on Apple Silicon it runs under emulation.
