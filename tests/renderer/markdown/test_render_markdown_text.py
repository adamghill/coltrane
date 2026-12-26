import pytest

from coltrane.renderer import MarkdownRenderer


@pytest.fixture
def markdown_renderer():
    return MarkdownRenderer()


def test_render_markdown_text(markdown_renderer):
    markdown_content = """---
title: My test markdown title
---

# {{ title }}
"""
    (content, metadata) = markdown_renderer.render_markdown_text(markdown_content)
    expected = '<h1 id="title">{{ title }}</h1>'

    assert metadata.get("title") == "My test markdown title"
    assert content.strip() == expected


def test_render_markdown_text_with_code_fence(markdown_renderer):
    markdown_content = """---
title: My test markdown title
---

# {{ title }}

```
this is a lot of code
```
"""

    (content, metadata) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<h1 id="title">{{ title }}</h1>
<pre><code>this is a lot of code
</code></pre>
"""

    assert metadata.get("title") == "My test markdown title"
    assert content == expected


def test_render_markdown_text_with_code_fence_with_language(markdown_renderer):
    markdown_content = """---
title: My test markdown title
---

# {{ title }}

```python
def blob():
    pass
```
"""

    (content, metadata) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<h1 id="title">{{ title }}</h1>
<div class="codehilite"><pre><span></span><code><span class="k">def</span> <span class="nf">blob</span><span class="p">():</span>
    <span class="k">pass</span>
</code></pre></div>
"""  # noqa: E501
    expected_variant = """<h1 id="title">{{ title }}</h1>
<div class="codehilite"><pre><span></span><code><span class="k">def</span><span class="w"> </span><span class="nf">blob</span><span class="p">():</span>
    <span class="k">pass</span>
</code></pre></div>
"""  # noqa: E501

    assert metadata.get("title") == "My test markdown title"
    assert content in (expected, expected_variant)


def test_render_markdown_text_with_code_fence_react(markdown_renderer):
    markdown_content = """---
title: My test markdown title
---

# {{ title }}

```javascript
function App() {
  return (
    <div style={{padding: "16px"}}></div>
  );
}
```
"""

    (content, metadata) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<h1 id="title">{{ title }}</h1>
<div class="codehilite"><pre><span></span><code><span class="kd">function</span><span class="w"> </span><span class="nx">App</span><span class="p">()</span><span class="w"> </span><span class="p">&#123;</span>
<span class="w">  </span><span class="k">return</span><span class="w"> </span><span class="p">(</span>
<span class="w">    </span><span class="o">&lt;</span><span class="nx">div</span><span class="w"> </span><span class="nx">style</span><span class="o">=</span><span class="p">&#123;&#123;</span><span class="nx">padding</span><span class="o">:</span><span class="w"> </span><span class="s2">"16px"</span><span class="p">&#125;&#125;</span><span class="o">&gt;&lt;</span><span class="err">/div&gt;</span>
<span class="w">  </span><span class="p">);</span>
<span class="p">&#125;</span>
</code></pre></div>
"""  # noqa: E501

    assert metadata.get("title") == "My test markdown title"
    assert content == expected


def test_render_markdown_text_with_back_ticks(markdown_renderer):
    markdown_content = """---
title: My test markdown title
---

# {{ title }}

`this is code`
"""

    (content, metadata) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<h1 id="title">{{ title }}</h1>
<p><code>this is code</code></p>
"""

    assert metadata.get("title") == "My test markdown title"
    assert content == expected


def test_render_markdown_text_with_html(markdown_renderer):
    markdown_content = '<abbr title="World Wide Web Consortium">W3C</abbr> and H<sub>2</sub>O'

    (content, _) = markdown_renderer.render_markdown_text(markdown_content)

    assert content == f"<p>{markdown_content}</p>\n"


def test_render_markdown_text_with_alert(markdown_renderer):
    (content, _) = markdown_renderer.render_markdown_text("> [!NOTE]\n> Remember this.")

    assert '<p class="markdown-alert-title">Note</p>' in content


def test_render_markdown_text_with_template_tag_in_code(markdown_renderer):
    (content, _) = markdown_renderer.render_markdown_text("`{{ title }}`")

    assert content == "<p><code>&#123;&#123; title &#125;&#125;</code></p>\n"


def test_render_href_with_django_template_language_with_spaces(markdown_renderer):
    markdown_content = """
[{{ link_name }}]({{ link_href }})
"""

    (actual, _) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<p><a href="{{ link_href }}">{{ link_name }}</a></p>
"""

    assert actual == expected


def test_render_href_with_django_template_language_without_spaces(markdown_renderer):
    markdown_content = """
[{{ link_name }}]({{link_href}})
"""

    (actual, _) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<p><a href="{{link_href}}">{{ link_name }}</a></p>
"""

    assert actual == expected


def test_render_img_with_django_template_language(markdown_renderer):
    markdown_content = """
![{{ image_alt }}]({% static 'images/test.jpg' %})
"""

    (actual, _) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<p><img src="{% static 'images/test.jpg' %}" alt="{{ image_alt }}" /></p>
"""

    assert actual == expected


def test_render_img_with_django_template_language_with_spaces(markdown_renderer):
    markdown_content = """
![{{ image_alt }}]({% static 'images/test.jpg' 'more' %})
"""

    (actual, _) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<p><img src="{% static 'images/test.jpg' 'more' %}" alt="{{ image_alt }}" /></p>
"""

    assert actual == expected


def test_render_img_with_django_template_language_with_spaces_double_quotes(
    markdown_renderer,
):
    markdown_content = """
![{{ image_alt }}]({% static "images/test.jpg" "more" %})
"""

    (actual, _) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<p><img src="{% static "images/test.jpg" "more" %}" alt="{{ image_alt }}" /></p>
"""

    assert actual == expected


def test_render_img_with_django_template_language_with_kwarg(markdown_renderer):
    markdown_content = """
![{{ image_alt }}]({% static 'images/test.jpg' more={{ something }} %})
"""

    (actual, _) = markdown_renderer.render_markdown_text(markdown_content)
    expected = """<p><img src="{% static 'images/test.jpg' more={{ something }} %}" alt="{{ image_alt }}" /></p>
"""

    assert actual == expected
