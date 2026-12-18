import matplotlib

matplotlib.use("Agg")

from gravity.cli import main  # noqa: E402


def test_still_png(tmp_path):
    out = tmp_path / "still.png"
    assert main(["-n", "20", "-s", "1", "--steps", "200", "--dpi", "40", "-o", str(out)]) == 0
    assert out.stat().st_size > 1000


def test_gif(tmp_path):
    out = tmp_path / "anim.gif"
    assert main(["-n", "20", "-s", "1", "--frames", "5", "--trails", "4", "--dpi", "30", "-o", str(out)]) == 0
    assert out.read_bytes()[:3] == b"GIF"


def test_labels_and_colours(tmp_path):
    out = tmp_path / "labels.png"
    args = ["-n", "5", "-s", "1", "--steps", "50", "--labels", "--cmap", "viridis", "--dpi", "40", "-o", str(out)]
    assert main(args) == 0
