"""Web commands: web search, web contents (offline, fake API)."""

import json
import unittest

from helpers import CliTest, core  # first: puts tests/ and the script on sys.path


class WebTest(CliTest):
    def quote(self):
        return self.fake.calls_to("POST", r"/price$")[-1]

    def submission(self):
        return self.fake.submissions()[-1]


class SearchTests(WebTest):
    def test_search_quotes_then_runs(self):
        res = self.run_cli("web", "search", "open", "source", "models", "--limit", "5",
                           "--excerpts", "--text", "2000", "--only-domain", "a.example",
                           "--only-domain", "b.example")
        self.assertEqual(res.code, 0, res.err)
        quote, sub = self.quote(), self.submission()
        self.assertEqual(quote.path, "/api/v2/web/search/price")
        self.assertEqual(sub.path, "/api/v2/web/search")
        self.assertEqual(quote.json, sub.json)
        self.assertEqual(sub.json, {"query": "open source models", "limit": 5,
                                    "only_domains": ["a.example", "b.example"],
                                    "include": {"text": {"max_length": 2000},
                                                "excerpts": True}})
        self.assertEqual(res.json["price"], self.fake.price)
        self.assertEqual(res.json["quoted_price"], self.fake.price)
        self.assertEqual(len(res.json["results"]), 2)
        self.assertEqual(res.json["results"][0]["preview"], "The most relevant passage.")
        with open(res.json["results_file"], encoding="utf-8") as handle:
            saved = json.load(handle)
        self.assertEqual(saved["results"][0]["text"], "Synthetic page text about the query.")

    def test_summary_with_question(self):
        res = self.run_cli("web", "search", "fox", "--summary-query", "Why red?", "--mode",
                           "balanced", "--freshness-hours", "0")
        self.assertEqual(res.code, 0, res.err)
        self.assertEqual(self.submission().json["include"],
                         {"summary": {"query": "Why red?"}, "freshness_hours": 0})
        self.assertEqual(res.json["results"][0]["preview"], "A short summary of the page.")

    def test_quote_only_submits_nothing(self):
        res = self.run_cli("web", "search", "fox", "--quote")
        self.assertEqual(res.code, 0, res.err)
        self.assertTrue(res.json["quote_only"])
        self.assertEqual(self.fake.submissions(), [])

    def test_over_the_cost_limit(self):
        self.fake.price = 1.0
        res = self.run_cli("web", "search", "fox")
        self.assertEqual(res.code, core.EXIT_OVER_BUDGET)
        self.assertEqual(self.fake.submissions(), [])

    def test_not_available_for_the_account(self):
        self.fake.route("POST", r"/web/search/price$", (404, {"message": "Not Found"}))
        res = self.run_cli("web", "search", "fox")
        self.assertEqual(res.code, core.EXIT_VALIDATION)
        self.assertIn("limited availability", res.error["hint"])
        self.assertEqual(self.fake.submissions(), [])

    def test_api_validation_passed_on(self):
        self.fake.route("POST", r"/web/search/price$", (422, {
            "message": "The limit field must not be greater than 25.",
            "errors": {"limit": ["The limit field must not be greater than 25."]}}))
        res = self.run_cli("web", "search", "fox", "--limit", "99")
        self.assertEqual(res.code, core.EXIT_VALIDATION)
        self.assertIn("greater than 25", res.error["message"])

    def test_failed_call_is_not_unknown_state(self):
        self.fake.route("POST", r"/web/search$", (503, {"message": "capacity",
                                                        "code": "capacity"}))
        res = self.run_cli("web", "search", "fox")
        self.assertEqual(res.code, core.EXIT_ERROR)
        self.assertIn("nothing was charged", res.error["message"])
        self.assertEqual(len(self.fake.submissions()), 1)

    def test_no_model(self):
        res = self.run_cli("web", "search", "fox", "--model", "x")
        self.assertEqual(res.code, core.EXIT_USAGE)
        self.assertEqual(self.fake.calls, [])


class ContentsTests(WebTest):
    def test_pages_with_status_and_reason(self):
        res = self.run_cli("web", "contents", "https://example.com/a",
                           "https://unreachable.example/page", "--text")
        self.assertEqual(res.code, 0, res.err)
        self.assertEqual(self.submission().json,
                         {"urls": ["https://example.com/a", "https://unreachable.example/page"],
                          "text": True})
        self.assertEqual(self.quote().path, "/api/v2/web/contents/price")
        pages = res.json["results"]
        self.assertEqual(pages[0]["status"], "ok")
        self.assertEqual(pages[0]["text_chars"], len("Synthetic page text about the query."))
        self.assertEqual((pages[1]["status"], pages[1]["reason"]), ("unknown", "fetch_failed"))
        self.assertEqual((res.json["pages_ok"], res.json["pages_failed"]), (1, 1))
        self.assertIn("not charged", res.json["note"])

    def test_needs_something_to_read(self):
        for extra in ([], ["--freshness-hours", "1"]):
            res = self.run_cli("web", "contents", "https://example.com/a", *extra)
            self.assertEqual(res.code, core.EXIT_USAGE)
        self.assertEqual(self.fake.calls, [])

    def test_search_flags_refused(self):
        res = self.run_cli("web", "contents", "https://example.com/a", "--text", "--limit", "3")
        self.assertEqual(res.code, core.EXIT_USAGE)
        self.assertEqual(self.fake.calls, [])

    def test_excerpts_query_and_summary(self):
        res = self.run_cli("web", "contents", "https://example.com/a", "--excerpts-query",
                           "pricing", "--summary")
        self.assertEqual(res.code, 0, res.err)
        self.assertEqual(self.submission().json, {"urls": ["https://example.com/a"],
                                                  "excerpts": {"query": "pricing"},
                                                  "summary": True})


if __name__ == "__main__":
    unittest.main()
