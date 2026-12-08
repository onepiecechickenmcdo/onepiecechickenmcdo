"""Check the layout and text produced when a new public project appears."""

from collections import Counter
from datetime import date
from pathlib import Path
import runpy
from xml.etree import ElementTree


scripts = Path(__file__).resolve().parent
profile = runpy.run_path(str(scripts / "update-profile.py"))
root = scripts.parent
repos = [{"name": "new_project", "nameWithOwner": "example/new_project", "description": "Research < tools"}]
first, last = date(2026, 9, 4), date(2026, 11, 26)
weeks = [1, *([0] * 10), 20]

svg = ElementTree.fromstring(profile["render_svg"](root / "assets/airport-tickets.svg", repos))
nodes = {node.get("id"): node for node in svg.iter() if node.get("id")}
assert svg.get("viewBox") == "0 0 1200 1106"
assert nodes["route-map"].get("transform") == "translate(0 53)"
projects = nodes["projects-clip"]
route = nodes["route-card"][0]
assert int(route.get("y")) + 53 - (int(projects.get("y")) + int(projects.get("height"))) == 22
assert nodes["route-map"].get("clip-path") == "url(#route-card)"
assert "20th in the Bifrost track" in list(nodes["route-map"].itertext())
assert "Research < tools" in list(nodes["recent-projects"].itertext())

readme = (root / "README.md").read_text(encoding="utf-8")
generate = profile["render_readme"]
counts = Counter({"commits": 20, "reviews": 1})
updated = generate(readme, repos, first, last, weeks, counts)
assert "Research &lt; tools" in updated
assert "20 commits and 1 review." in updated
assert updated == generate(updated, repos, first, last, weeks, counts)
assert "new_project" not in generate(updated, [], first, last, weeks, counts)

for name in ("pokefolio", "poke-folio", "Poke_Folio", "Pokéfolio"):
    assert not profile["public"]({"nameWithOwner": f"example/{name}", "isPrivate": False})
assert profile["public"]({"nameWithOwner": "example/research", "isPrivate": False})
assert not profile["public"]({"nameWithOwner": "example/research", "isPrivate": True})

for count in range(4):
    rendered = profile["render_svg"](root / "assets/airport-tickets.svg", repos * count)
    assert "pokéfolio" not in rendered.casefold() and "PKF" not in rendered
    image = ElementTree.fromstring(rendered)
    ids = {node.get("id"): node for node in image.iter() if node.get("id")}
    board = ids["projects-clip"]
    route = ids["route-card"][0]
    assert int(route.get("y")) + 53 * count - (int(board.get("y")) + int(board.get("height"))) == 22
    assert image.get("height") == str(1053 + 53 * count)
    assert len(list(ids["route-map"].iter(f"{{{profile['SVG']}}}circle"))) == 2
    labels = list(ids["recent-projects"].iter(f"{{{profile['SVG']}}}text"))
    assert [int(label.get("y")) for label in labels[::2]] == [744 + 53 * index for index in range(count)]
assert "pokéfolio" not in updated.casefold()
assert "Portfolio" in updated
assert "ASY → PFL · SEAT 1A" in list(svg.itertext())
assert "IN DEVELOPMENT" in list(svg.itertext())
