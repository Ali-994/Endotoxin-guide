import re
import design


def test_clickable_elements_never_use_transform():
    """transform on :hover/:active moves/shrinks the button under the pointer, so clicks near its edges are lost."""
    for rule in re.findall(r"([^{}]+)\{([^{}]*)\}", design.CSS):
        selector, body = rule
        if re.search(r"stBaseButton|\.btn\b|data-baseweb=\"tab\"", selector):
            assert "transform" not in body, selector.strip()


def test_name_only_no_job_title():
    h = design.hero("T", "S", ["a"], "By", "Ali Al-Moustafa")
    c = design.contact("Ali Al-Moustafa", "a@b.c", "123", "WA", "Mail", "copy")
    assert "Consultant" not in h + c and "Ali Al-Moustafa" in h and "Ali Al-Moustafa" in c
