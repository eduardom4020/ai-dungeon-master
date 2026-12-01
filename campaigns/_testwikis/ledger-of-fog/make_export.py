"""Writes ledger-of-fog.xml: a test wiki in a format very different from the
system's "ideal" one (Markdown pages, Markdown links, ## sections). This is
what an existing MediaWiki / Fandom wiki hands you: one XML export
(Special:Export) whose pages are wikitext, with infobox templates,
== headings ==, '''bold''', [[links|labels]], categories, <ref> notes,
tables, a redirect and a category page.

The world: contemporary Valparaíso, with a supernatural phenomenon that
regular people don't notice. Adventurous and mysterious. Run:
    python make_export.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

PAGES = {}

PAGES["Main Page"] = (0, """__NOTOC__
'''Welcome to the Ledger of Unmapped Places''', the wiki about the [[Interstitial|interstitials]] of [[Valparaíso]]: the stairways that, on foggy nights, have one flight too many.

Most people climb the city's hundreds of public stairways every day and never notice anything. That is the point: [[The Smoothing]] makes sure of it. This wiki is for the rest of us.

== Start here ==
* [[Interstitial]] - what they are and the known rules
* [[The Smoothing]] - why nobody remembers
* [[Sociedad de Ascensoristas]] - the people who have kept count since 1911
* [[Things carried back]] - what comes out of them
* [[Ofelia Baeza]] - '''missing since the Long Fog''' (see her page if you have any information)

== Latest edits ==
{| class="wikitable"
! Page !! Edit
|-
| [[Ofelia Baeza]] || added last known ledger entry
|-
| [[Meridiano Data]] || new LiDAR anomaly near [[Cerro Alegre]]
|-
| [[Colectivo Nudo]] || three new knots photographed on Calle Templeman
|}

[[Category:Portal]]""")

PAGES["Interstitial"] = (0, """{{Infobox phenomenon
| name        = Interstitial
| other_names = ''escalera de más'' (an extra stair), ''pasada''
| first_logged = 1911, [[Sociedad de Ascensoristas]]
| conditions  = coastal fog (''camanchaca''); the walker is not looking at a screen
| known_count = 214 logged entrances (as of the last [[Libro de Niebla|ledger]] count)
}}
An '''interstitial''' is a passage that exists only between two real places. In [[Valparaíso]] it almost always takes the form of a stairway: on foggy nights one of the city's public stairways has a flight that is not there in daylight. Climbing or descending it leads somewhere it should not: another hill, the same street in another decade, or a few rooms that belong to no building.<ref>Ledger entries 1911-2023, transcribed by [[Ofelia Baeza]].</ref>

== Known rules ==
These were worked out by the [[Sociedad de Ascensoristas]] over a century of entries. None of them has ever been broken, as far as anyone remembers, which, given [[The Smoothing]], is not saying much.
# An interstitial opens only while the fog is thick enough to hide the bay.
# It shows itself only to someone who is '''not''' looking at a phone, a camera or a map on a screen. Paper maps are fine.
# It closes when the fog lifts. Anyone still inside comes out wherever the passage ends at that moment, which is not always in Valparaíso.
# Clocks carried through lose time: usually minutes, once eleven years.
# Whatever you bring back is slightly changed. See [[Things carried back]].

== Kinds ==
=== Crossings ===
The commonest kind: a stair that joins two hills which are not next to each other. The walk takes a few minutes instead of an hour.

=== Echoes ===
The stair leads to the same street, but in another year. Walkers report old trams, shop signs of businesses that closed long ago, and people who look at them as if they were the strangers.

=== Rooms ===
A handful of entries describe rooms with no outside: a dry kitchen with the kettle still warm, a waiting room with numbered chairs, a library of handwritten street maps. Nobody has found the same room twice.

== Theories ==
Nobody knows why it happens. The ascensoristas say the city was built so fast up so many hills that "it never finished deciding where things are". [[Meridiano Data]] has a less poetic theory and a patent application.{{citation needed}}

[[Category:Phenomena]]""")

PAGES["Interstitials"] = (0, "#REDIRECT [[Interstitial]]")

PAGES["The Smoothing"] = (0, """'''The Smoothing''' is the name the wiki uses for the way [[Interstitial|interstitials]] are forgotten.

Within about an hour of using one, most people remember only an ordinary walk. The extra stair, the wrong street, the room: all of it smooths into "I must have taken the long way". Photos taken nearby come out of focus or show a normal stairway.

== What resists it ==
* Writing it down '''by hand''' while it is still fresh. Typed notes smooth over like memories do; ink on paper does not. This is why the [[Sociedad de Ascensoristas]] keeps the [[Libro de Niebla]] on paper.
* Repetition. People who have used many interstitials, such as old ascensor operators, seem to forget less.
* Children under about ten. Nobody believes them.

== Side effects ==
Regular walkers sometimes feel a moment of déjà vu at the foot of certain stairs, or count the steps twice and get two different numbers. Most of the city lives with that and never thinks about it again.

[[Category:Phenomena]]""")

PAGES["Valparaíso"] = (0, """{{Infobox city
| name     = Valparaíso
| country  = Chile
| known_for = forty-two hills, funiculars (''ascensores''), stairways, street murals
| fog      = ''camanchaca'', most nights from autumn to spring
}}
'''Valparaíso''' is a port city on the Pacific coast of Chile, built on a narrow strip of flat land and the steep hills (''cerros'') around the bay. The hills are joined by hundreds of public stairways and by the old funiculars, the '''ascensores''', some more than a hundred years old.

For the purposes of this wiki it is also the city with the most logged [[Interstitial|interstitials]] in the world. Entries elsewhere exist (Genoa, Lisbon, Wellington) but are rare.

== Places on this wiki ==
* [[Cerro Alegre]] - murals, steep stairs, the densest cluster of entrances
* [[Ascensor Polanco]] - where the [[Sociedad de Ascensoristas]] meets
* The '''Muelle Prat''' pier, where the fog comes in first

[[Category:Places]]""")

PAGES["Cerro Alegre"] = (0, """'''Cerro Alegre''' is one of the hills of [[Valparaíso]]: narrow streets, painted houses, steep stairways and murals on almost every wall. Tourists photograph it all day, which, according to the [[Interstitial#Known rules|rules]], is exactly why so few of them ever see anything.

It has the densest cluster of logged interstitials in the city: 38 entries in the [[Libro de Niebla]]. The [[Colectivo Nudo]] has painted a knot near most of them.

== Known entrances ==
{| class="wikitable"
! Stair !! Kind !! Notes
|-
| Pasaje Bavestrello || Crossing || comes out on Cerro Polanco, near the [[Ascensor Polanco]] tower
|-
| Calle Templeman, upper flight || Echo || 1970s; a bakery that closed in 1983 is open
|-
| Escalera Fischer || Room || the "waiting room with numbered chairs"; logged twice, which should not be possible
|}

[[Category:Places]]""")

PAGES["Ascensor Polanco"] = (0, """{{Infobox place
| name    = Ascensor Polanco
| type    = vertical lift and tunnel
| opened  = 1916
| hill    = Cerro Polanco
}}
'''Ascensor Polanco''' is one of the old funiculars of [[Valparaíso]], and the only true vertical lift: a tunnel cut into the hill leads to a lift shaft and a wooden tower with a footbridge at the top.

The '''old machine room''' under the tower is where the [[Sociedad de Ascensoristas]] meets, by permission of nobody in particular. The [[Libro de Niebla]] is kept there, in a steel cabinet that also holds spare cable and a thermos.

[[Tomás Ilabaca]] is almost always there on foggy nights.

[[Category:Places]]""")

PAGES["Sociedad de Ascensoristas"] = (0, """{{Infobox organization
| name     = Sociedad de Ascensoristas
| founded  = 1911
| members  = about a dozen, most of them retired ascensor operators
| base     = old machine room of the [[Ascensor Polanco]]
| keeps    = the [[Libro de Niebla]]
}}
The '''Sociedad de Ascensoristas''' (Society of Lift Operators) is an informal society of current and retired operators of [[Valparaíso]]'s funiculars. Since 1911 its members have written down by hand every [[Interstitial|interstitial]] they or anyone they trust has used: where, when, what kind, what came back.

They are not a secret society, exactly. They are just old men and women who meet on foggy nights, and nobody asks.

== Members ==
* [[Tomás Ilabaca]], 74, the oldest member, operator at Polanco for 41 years
* [[Ofelia Baeza]], the ledger-keeper and the only member under sixty (''missing'')

== Rules of the Society ==
* Never go through alone.
* Write it down before you sleep.
* Never sell what you carry back.

The third rule is why the Society does not speak to [[Meridiano Data]].

[[Category:Organizations]]""")

PAGES["Libro de Niebla"] = (0, """The '''Libro de Niebla''' (Book of Fog) is the ledger of the [[Sociedad de Ascensoristas]]: eleven handwritten volumes, 1911 to the present, logging every known [[Interstitial|interstitial]] in [[Valparaíso]].

It is kept in the old machine room of the [[Ascensor Polanco]]. Because of [[The Smoothing]], it is the only reliable record of the phenomenon anywhere.

[[Ofelia Baeza]] was transcribing it when she disappeared. Her last entry, in volume XI, is quoted on her page.

[[Category:Objects]]""")

PAGES["Ofelia Baeza"] = (0, """{{Infobox person
| name        = Ofelia Baeza
| age         = 29
| occupation  = cartographer; ledger-keeper of the [[Sociedad de Ascensoristas]]
| status      = '''missing''' since the Long Fog (three weeks ago)
| last_seen   = [[Cerro Alegre]], Escalera Fischer, 23:40
}}
'''Ofelia Baeza''' is a cartographer from [[Valparaíso]] and the youngest member of the [[Sociedad de Ascensoristas]], who made her keeper of the [[Libro de Niebla]]. She was transcribing the ledger and drawing the first map of every logged entrance.

== Disappearance ==
During the '''Long Fog''', three nights of unbroken fog three weeks ago, Ofelia went out alone, against the first rule of the Society. She was last seen at the foot of the Escalera Fischer on [[Cerro Alegre]].

Her last entry in the ledger reads:
<blockquote>''A stair that goes down to the sea and keeps going. It was on no map until tonight, and now it is on mine. I'm going to count the steps.''</blockquote>

Her paper map of the entrances is missing too. [[Meridiano Data]] says it has nothing to do with it.

== Notes ==
* Her phone was found switched off on the second step of the Escalera Fischer.
* Her watch, found the next morning on the Muelle Prat pier, was eleven minutes slow.<ref>Reported by [[Tomás Ilabaca]].</ref>

[[Category:People]]
[[Category:Missing]]""")

PAGES["Tomás Ilabaca"] = (0, """{{Infobox person
| name       = Tomás Ilabaca
| age        = 74
| occupation = retired operator of the [[Ascensor Polanco]] (41 years)
| member_of  = [[Sociedad de Ascensoristas]]
}}
'''Tomás Ilabaca''' is the oldest member of the [[Sociedad de Ascensoristas]]. He spends foggy nights in the old machine room of the [[Ascensor Polanco]] with a thermos of tea and the [[Libro de Niebla]].

He has used more [[Interstitial|interstitials]] than anyone alive and remembers most of them, which he says is "the price of paying attention for forty years". He is patient, dry, and does not trust anyone who arrives looking at a phone.

He taught [[Ofelia Baeza]] the rules and blames himself for her going out alone. He will not say so.

[[Category:People]]""")

PAGES["Colectivo Nudo"] = (0, """The '''Colectivo Nudo''' (Knot Collective) is a group of anonymous street artists in [[Valparaíso]]. Among the murals of [[Cerro Alegre]] they paint small rope knots, always the same simple design, beside the stairs where an [[Interstitial|interstitial]] has opened.

Nobody knows whether they work with the [[Sociedad de Ascensoristas]] or just watch the same stairs. Tourists think the knots are a logo.

A knot painted '''upside down''' is said to mean "don't".

[[Category:Organizations]]""")

PAGES["Meridiano Data"] = (0, """{{Infobox company
| name     = Meridiano Data
| industry = street mapping, LiDAR scanning
| founded  = 2019
| hq       = Santiago, with a field office in [[Valparaíso]]
}}
'''Meridiano Data''' is a mapping start-up whose scanning vans drive [[Valparaíso]] every week. Its LiDAR keeps recording stairways that are not there in daylight, which it calls "geometry anomalies" in public and something else in a patent application.

The company has offered the [[Sociedad de Ascensoristas]] a great deal of money for the [[Libro de Niebla]]. The answer was the Society's third rule.

Its field manager has asked around about [[Ofelia Baeza]]'s missing map, which the company says it has never heard of.

[[Category:Organizations]]""")

PAGES["Things carried back"] = (0, """What comes back through an [[Interstitial|interstitial]] is never quite what went in. The [[Libro de Niebla]] lists:
* coins of the right country with dates that have not happened yet;
* a ferry ticket from [[Valparaíso]] to an island that is not on any chart;
* a newspaper, dated correctly, with a different weather forecast;
* keys that open nothing in this city;
* and, once, a second copy of the walker's own wristwatch, eleven minutes slow.

The [[Sociedad de Ascensoristas]] keeps the objects in the machine room and never sells them.

[[Category:Objects]]""")

PAGES["Category:Places"] = (14, "Places in [[Valparaíso]] with logged [[Interstitial|interstitials]].")


def main():
    out = ['<mediawiki xmlns="http://www.mediawiki.org/xml/export-0.11/" version="0.11" xml:lang="en">',
           "  <siteinfo>", "    <sitename>Ledger of Unmapped Places</sitename>",
           "    <generator>MediaWiki 1.41.1</generator>", "  </siteinfo>"]
    for i, (title, (ns, text)) in enumerate(PAGES.items(), start=1):
        out += ["  <page>", f"    <title>{escape(title)}</title>", f"    <ns>{ns}</ns>", f"    <id>{i}</id>"]
        if text.startswith("#REDIRECT"):
            target = text.split("[[", 1)[1].split("]]", 1)[0]
            out.append(f'    <redirect title="{escape(target)}" />')
        out += ["    <revision>", f"      <id>{1000 + i}</id>", "      <timestamp>2026-11-02T21:14:00Z</timestamp>",
                "      <contributor><username>FogWalker</username><id>7</id></contributor>",
                "      <model>wikitext</model>", "      <format>text/x-wiki</format>",
                f'      <text bytes="{len(text.encode())}" xml:space="preserve">{escape(text)}</text>',
                "    </revision>", "  </page>"]
    out.append("</mediawiki>")
    Path(__file__).with_name("ledger-of-fog.xml").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
