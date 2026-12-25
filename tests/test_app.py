import unittest
from streamlit.testing.v1 import AppTest

class AppTests(unittest.TestCase):
    def test_dashboard_and_research(self):
        app = AppTest.from_file("app.py", default_timeout=30).run()
        self.assertFalse(app.exception)
        app.text_input[0].set_value("Down syndrome heart hearing").run()
        self.assertFalse(app.exception)
        self.assertTrue(any("Down syndrome and health needs" in e.label for e in app.expander))
        app.sidebar.selectbox[0].set_value("Lower secondary").run()
        self.assertFalse(app.exception)

if __name__ == "__main__":
    unittest.main()
