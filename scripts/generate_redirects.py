#!/usr/bin/env python3
"""Generate the blog's static legacy redirects after Quarto renders."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


LEGACY_POSTS = (
    "varying-coefficient-boosting-for-geospatial-and-temporal-data",
    "with-pytorch-i-can-gradient-boost-anything",
    "winning-with-simple-not-even-linear-time-series-models",
    "varying-coefficient-garch",
    "when-point-forecasts-are-completely-useless",
    "why-i-prefer-probabilistic-forecasts-hitting-time-probabilities",
    "random-forests-and-boosting-for-arch-like-volatility-forecasts",
    "forecasting-with-decision-trees-and-random-forests",
    "multivariate-garch-with-python-and-tensorflow",
    "cointegrated-time-series-and-when-differencing-might-be-bad",
    "facebook-prophet-covid-and-why-i-dont-trust-the-prophet",
    "probabilistic-cusum-for-change-point-detection",
    "multivariate-probabilistic-time-series-forecasting-with-lstm-and-gaussian-copula",
    "lets-make-garch-more-flexible-with-normalizing-flows",
    "arma-forecasting-for-non-gaussian-time-series-data-using-copulas",
    "bayesian-machine-learning-and-julia-are-a-match-made-in-heaven",
    "when-is-bayesian-machine-learning-actually-useful",
    "a-gaussian-process-model-for-heteroscedasticity",
)

HOST_REDIRECT = """<script>
      if (window.location.hostname === "www.sarem-seitz.com") {
        window.location.replace(
          "https://sarem-seitz.com" + window.location.pathname +
          window.location.search + window.location.hash
        );
      }
    </script>"""


def redirect_page(target: str) -> str:
    escaped_target = target.replace("&", "&amp;").replace('"', "&quot;")
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta http-equiv="refresh" content="0;url={escaped_target}">
    <link rel="canonical" href="{escaped_target}">
    <title>Redirecting</title>
  </head>
  <body>
    <p>Redirecting to <a href="{escaped_target}">{escaped_target}</a>.</p>
    <script>
      const target = new URL({json.dumps(target)}, window.location.origin);
      target.search = window.location.search;
      window.location.replace(target.href);
    </script>
  </body>
</html>
"""


def write_page(output_dir: Path, source_path: str, target: str) -> None:
    relative = source_path.lstrip("/")
    page_path = output_dir / relative / "index.html" if source_path.endswith("/") else output_dir / relative
    page_path.parent.mkdir(parents=True, exist_ok=True)
    page_path.write_text(redirect_page(target), encoding="utf-8")


def write_404(output_dir: Path) -> None:
    rules = [
        {"prefix": f"/blog/{slug}", "target": f"/posts/{slug}.html", "wildcard": True}
        for slug in LEGACY_POSTS
    ] + [
        {"prefix": f"/{slug}", "target": f"/posts/{slug}.html", "wildcard": True}
        for slug in LEGACY_POSTS
    ] + [
        {"prefix": f"/posts/{slug}", "target": f"/posts/{slug}.html", "wildcard": False}
        for slug in LEGACY_POSTS
    ]
    html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Redirecting</title>
  </head>
  <body>
    <p>The requested page has moved.</p>
    <script>
      const rules = {json.dumps(rules, separators=(",", ":"))};
      const path = window.location.pathname;
      const rule = rules.find((candidate) => candidate.wildcard
        ? path.startsWith(candidate.prefix)
        : path === candidate.prefix || path === candidate.prefix + "/");
      if (rule) {{
        const target = new URL(rule.target, window.location.origin);
        target.search = window.location.search;
        window.location.replace(target.href);
      }}
    </script>
  </body>
</html>
"""
    (output_dir / "404.html").write_text(html, encoding="utf-8")


def inject_host_redirect(output_dir: Path) -> None:
    html_files = sorted(output_dir.rglob("*.html"))
    if not html_files:
        raise ValueError(f"No HTML files found under {output_dir}")
    for path in html_files:
        content = path.read_text(encoding="utf-8")
        if "window.location.hostname === \"www.sarem-seitz.com\"" in content:
            continue
        if "</head>" not in content:
            raise ValueError(f"Missing </head> in rendered page: {path}")
        path.write_text(
            content.replace("</head>", f"{HOST_REDIRECT}\n  </head>", 1),
            encoding="utf-8",
        )


def validate(output_dir: Path) -> None:
    expected = [
        output_dir / "posts" / slug / "index.html"
        for slug in LEGACY_POSTS
    ] + [
        output_dir / f"{slug}.html"
        for slug in LEGACY_POSTS
    ]
    missing = [str(path) for path in expected if not path.is_file()]
    if missing:
        raise ValueError("Missing generated redirect pages:\n" + "\n".join(missing))
    if not (output_dir / "404.html").is_file():
        raise ValueError("Missing generated 404.html fallback")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)
    for slug in LEGACY_POSTS:
        target = f"/posts/{slug}.html"
        write_page(args.output_dir, f"/posts/{slug}/", target)
        write_page(args.output_dir, f"/{slug}.html", target)
    write_404(args.output_dir)
    inject_host_redirect(args.output_dir)
    validate(args.output_dir)
    print(f"validated {len(LEGACY_POSTS) * 2} static redirect pages and 404.html")


if __name__ == "__main__":
    main()
