"""Tests for news and event generation."""

from pathlib import Path

from harvest.config import NewsEvent
from harvest.news import DEFAULT_PARTIALS_DIR, resolve_partials_dir
from harvest.news import (
    event_detail_link,
    generate_archive_by_year,
    generate_home_cards,
    generate_recent_events,
    output_partials,
)


def test_archive_includes_recent_and_archived_events():
    events = [
        {
            "id": "recent-event",
            "status": "recent",
            "type": "assembly",
            "title": "Recent Event",
            "date": "2026-01-10",
        },
        {
            "id": "archived-event",
            "status": "archived",
            "type": "workshop",
            "title": "Archived Event",
            "date": "2026-01-05",
        },
        {
            "id": "upcoming-event",
            "status": "upcoming",
            "type": "training",
            "title": "Upcoming Event",
            "date": "2026-06-01",
        },
    ]

    archive = generate_archive_by_year(events)
    content = "\n".join(archive[2026])

    assert "Recent Event" in content
    assert "Archived Event" in content
    assert "Upcoming Event" not in content


def test_generate_home_cards_prefers_upcoming_events():
    events = [
        {
            "status": "recent",
            "type": "announcement",
            "title": "Recent Event",
            "date": "2026-01-10",
            "description": "Recent update",
        },
        {
            "status": "upcoming",
            "type": "training",
            "title": "Upcoming Event",
            "date": "2026-06-01",
            "description": "Upcoming training",
            "url": "https://example.org/training",
        },
    ]

    content = "\n".join(generate_home_cards(events, limit=1))

    assert "Upcoming Event" in content
    assert "https://example.org/training[Upcoming Event]" in content
    assert "Recent Event" not in content


def test_generate_home_cards_defaults_to_four_events():
    events = [
        {
            "status": "recent",
            "type": "announcement",
            "title": f"Recent Event {idx}",
            "date": f"2026-01-0{idx}",
            "description": "Recent update",
        }
        for idx in range(1, 6)
    ]

    content = "\n".join(generate_home_cards(events))

    assert "Recent Event 5" in content
    assert "Recent Event 4" in content
    assert "Recent Event 3" in content
    assert "Recent Event 2" in content
    assert "Recent Event 1" not in content


def test_featured_news_is_selected_but_home_cards_are_displayed_by_date():
    events = [
        NewsEvent(id="upcoming", status="upcoming", type="assembly", title="General Assembly",
                  date="2027-01-18"),
        NewsEvent(id="release", status="recent", type="announcement", title="Report release",
                  date="2026-11-30", featured=True),
        NewsEvent(id="newsletter", status="recent", type="announcement", title="Newsletter",
                  date="2026-11-30"),
        NewsEvent(id="webinar", status="recent", type="webinar", title="June webinar",
                  date="2026-06-26"),
        NewsEvent(id="forum", status="archived", type="external", title="Past forum",
                  date="2026-11-17", featured=True),
    ]
    data = [event.model_dump() for event in events]

    assert "Report release" in "\n".join(generate_home_cards(data, limit=1))
    content = "\n".join(generate_home_cards(data))

    assert "Upcoming · *Jan 18, 2027*" in content
    assert (
        content.index("General Assembly")
        < content.index("Report release")
        < content.index("Newsletter")
        < content.index("June webinar")
    )
    assert "Past forum" not in content


def test_event_detail_link_skips_missing_page_xref():
    event = {
        "page": "news/2099/missing.adoc",
        "url": "https://example.org/archive",
    }

    assert event_detail_link(event, "Read full recap →", "External details") == (
        "https://example.org/archive[External details]"
    )


def test_event_detail_link_returns_empty_without_existing_target():
    event = {"page": "news/2099/missing.adoc"}

    assert event_detail_link(event, "Read full recap →", "External details") == ""


def test_recent_events_shows_latest_announcements_once_as_cards():
    events = [
        NewsEvent(id="older", status="recent", type="announcement", title="Older announcement",
                  date="2026-11-15"),
        NewsEvent(id="release", status="recent", type="announcement", title="Report release",
                  date="2026-11-30", url="https://example.org/release"),
        NewsEvent(id="newsletter", status="recent", type="announcement", title="Newsletter",
                  date="2026-11-30", url="https://example.org/newsletter", link_text="Read the highlights →"),
        NewsEvent(id="webinar", status="recent", type="webinar", title="Webinar",
                  date="2026-11-30"),
    ]

    content = "\n".join(generate_recent_events([event.model_dump() for event in events]))
    cards, table = content.split("|===", 1)

    assert cards.count("[.card]") == 2
    assert "Report release" in cards
    assert "https://example.org/newsletter[Read the highlights →]" in cards
    assert "Report release" not in table
    assert "Newsletter" not in table
    assert "Older announcement" in table
    assert "Webinar" in table


def test_output_partials_writes_homepage_news(tmp_path):
    config = {
        "events": [
            {
                "status": "recent",
                "type": "announcement",
                "title": "Recent Event",
                "date": "2026-01-10",
                "description": "Recent update",
            }
        ]
    }

    output_partials(config, tmp_path)

    assert (tmp_path / "news-home.adoc").exists()
    homepage = (tmp_path / "news-home.adoc").read_text(encoding="utf-8")
    assert "[.grid.grid-fit.gap-2]" in homepage
    assert "Recent Event" in homepage


def test_resolve_partials_dir_uses_unified_output_config(tmp_path):
    exama = tmp_path / "exama.yaml"
    exama.write_text(
        "output:\n  partials_dir: custom/partials\n",
        encoding="utf-8",
    )

    assert resolve_partials_dir(exama) == Path("custom/partials")


def test_resolve_partials_dir_falls_back_to_antora_partials(tmp_path):
    assert resolve_partials_dir(tmp_path / "missing.yaml") == DEFAULT_PARTIALS_DIR
