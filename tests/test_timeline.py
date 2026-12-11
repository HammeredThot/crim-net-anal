import unittest

from backend.app.services.timeline import (
    extract_timeline,
    sort_timeline,
    filter_timeline
)


class TestTimeline(unittest.TestCase):

    def setUp(self):
        def edge(id, relationship_type, properties):
            return {
                "id": id,
                "source": "A",
                "target": "B",
                "relationship_type": relationship_type,
                "properties": properties
            }

        self.graph_data = {
            "edges": [
                edge("C001", "CALLED", {
                    "timestamp": "2026-01-10T10:00:00+05:30"
                }),
                edge("T001", "TRANSFERRED", {
                    "timestamp": "2026-01-15T12:00:00+05:30"
                }),
                edge("M001", "MET", {
                    "timestamp": "2026-01-25T09:00:00+05:30"
                }),
                edge("W001", "WORKS_FOR", {
                    "since": "2020-04-01",
                    "until": None
                }),
                edge("OW001", "OWNS", {
                    "since": "2023-01-01",
                    "until": "2025-12-31"
                }),
                edge("AS001", "ASSOCIATED_WITH", {
                    "recorded_at": "2026-01-20T10:00:00+05:30"
                }),
                edge("TR001", "TRAVELED_TO", {
                    "timestamp": "2026-01-12T08:00:00+05:30"
                }),
                edge("LA001", "LOCATED_AT", {
                    "timestamp": "2026-01-18T09:00:00+05:30"
                })
            ]
        }

        self.events = extract_timeline(self.graph_data)

    def test_extract_all_relationship_types(self):
        self.assertEqual(len(self.events), 8)

    def test_point_event(self):
        event = self.events[0]
        self.assertEqual(event["event_type"], "point")
        self.assertEqual(event["start"], event["end"])

    def test_open_ended_period(self):
        event = next(e for e in self.events if e["id"] == "W001")
        self.assertEqual(event["event_type"], "period")
        self.assertIsNone(event["end"])

    def test_closed_period(self):
        event = next(e for e in self.events if e["id"] == "OW001")
        self.assertEqual(event["end"], "2025-12-31")

    def test_association_recorded_at(self):
        event = next(e for e in self.events if e["id"] == "AS001")
        self.assertEqual(
            event["start"],
            "2026-01-20T10:00:00+05:30"
        )

    def test_missing_timestamp(self):
        graph_data = {
            "edges": [{
                "id": "C002",
                "source": "A",
                "target": "B",
                "relationship_type": "CALLED",
                "properties": {}
            }]
        }
        self.assertEqual(extract_timeline(graph_data), [])

    def test_missing_period_start(self):
        graph_data = {
            "edges": [{
                "id": "W002",
                "source": "A",
                "target": "B",
                "relationship_type": "WORKS_FOR",
                "properties": {"until": None}
            }]
        }
        self.assertEqual(extract_timeline(graph_data), [])

    def test_chronological_sorting(self):
        result = sort_timeline(self.events)
        self.assertEqual(
            [e["id"] for e in result],
            [
                "W001", "OW001", "C001", "TR001",
                "T001", "LA001", "AS001", "M001"
            ]
        )

    def test_timezone_sorting(self):
        events = [
            {"id": "A", "start": "2026-01-01T10:00:00+05:30"},
            {"id": "B", "start": "2026-01-01T03:00:00+00:00"}
        ]
        result = sort_timeline(events)
        self.assertEqual([e["id"] for e in result], ["B", "A"])

    def test_equal_timestamp_sorting(self):
        events = [
            {"id": "B", "start": "2026-01-01T10:00:00+05:30"},
            {"id": "A", "start": "2026-01-01T10:00:00+05:30"}
        ]
        result = sort_timeline(events)
        self.assertEqual([e["id"] for e in result], ["A", "B"])

    def test_no_filters(self):
        result = filter_timeline(self.events)
        self.assertEqual(len(result), 8)

    def test_relationship_filter(self):
        result = filter_timeline(
            self.events,
            relationship_type="CALLED"
        )
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["id"], "C001")

    def test_date_range(self):
        result = filter_timeline(
            self.events,
            start_date="2026-01-10",
            end_date="2026-01-20"
        )
        self.assertEqual(
            [e["id"] for e in result],
            ["W001", "C001", "TR001", "T001", "LA001", "AS001"]
        )

    def test_start_date_only(self):
        result = filter_timeline(
            self.events,
            start_date="2026-01-21"
        )
        self.assertEqual(
            [e["id"] for e in result],
            ["W001", "M001"]
        )

    def test_end_date_only(self):
        result = filter_timeline(
            self.events,
            end_date="2025-12-31"
        )
        self.assertEqual(
            [e["id"] for e in result],
            ["W001", "OW001"]
        )

    def test_period_overlap(self):
        result = filter_timeline(
            self.events,
            start_date="2024-01-01",
            end_date="2024-12-31"
        )
        self.assertEqual(
            [e["id"] for e in result],
            ["W001", "OW001"]
        )

    def test_inclusive_date_boundaries(self):
        result = filter_timeline(
            self.events,
            start_date="2026-01-10",
            end_date="2026-01-10",
            relationship_type="CALLED"
        )
        self.assertEqual(len(result), 1)

    def test_combined_filters(self):
        result = filter_timeline(
            self.events,
            start_date="2026-01-01",
            end_date="2026-01-20",
            relationship_type="TRANSFERRED"
        )
        self.assertEqual([e["id"] for e in result], ["T001"])

    def test_invalid_date_range(self):
        with self.assertRaises(ValueError):
            filter_timeline(
                self.events,
                start_date="2026-01-20",
                end_date="2026-01-10"
            )

    def test_invalid_date_format(self):
        with self.assertRaises(ValueError):
            filter_timeline(
                self.events,
                start_date="invalid"
            )

    def test_no_matching_events(self):
        result = filter_timeline(
            self.events,
            start_date="2027-01-01",
            relationship_type="CALLED"
        )
        self.assertEqual(result, [])

    def test_empty_graph(self):
        self.assertEqual(extract_timeline({"edges": []}), [])

    def test_empty_timeline(self):
        self.assertEqual(filter_timeline([]), [])


if __name__ == "__main__":
    unittest.main()
