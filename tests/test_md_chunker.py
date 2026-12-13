from rag_md_chunker import chunk_markdown


def test_breadcrumbs_and_fence():
    md = "# Guide\n\nIntro text.\n\n## Install\n\n```bash\npip install x\n```\n\nDone."
    chunks = chunk_markdown(md, max_chars=500)
    assert chunks[0].breadcrumb == ("Guide",)
    install = [c for c in chunks if "Install" in c.breadcrumb][0]
    assert install.breadcrumb == ("Guide", "Install")
    assert "```bash" in install.text


def test_long_split():
    text = "# T\n\n" + ("word " * 500)
    chunks = chunk_markdown(text, max_chars=200)
    assert len(chunks) > 1
    assert all(len(c.text) <= 260 for c in chunks)


def test_cli_json(tmp_path, capsys):
    from rag_md_chunker.cli import main

    f = tmp_path / "a.md"
    f.write_text("# Title\n\nBody text here.\n")
    assert main([str(f), "--json"]) == 0
    assert '"breadcrumb"' in capsys.readouterr().out
