import sqlite3

import pytest
from streamlit.testing.v1 import AppTest

from build import DB
from collect import ROOT


def test_pages():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=45).run()
    assert not app.exception
    if not DB.exists():
        assert app.button[0].label == "Download & train"
        return
    assert len(app.sidebar.radio[0].options) == 8
    for page in app.sidebar.radio[0].options:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page
        assert app.title[0].value == page


@pytest.mark.skipif(
    not DB.exists(), reason="Run python build.py for integration checks"
)
def test_snapshot():
    with sqlite3.connect(DB) as con:

        def scalar(sql):
            return con.execute(sql).fetchone()[0]

        assert (
            scalar(
                "SELECT count(*) FROM (SELECT mid FROM shots GROUP BY mid HAVING count(DISTINCT fold)>1)"
            )
            == 0
        )
        assert scalar("SELECT sum(shots) FROM players") == scalar(
            "SELECT count(*) FROM shots"
        )
        assert (
            abs(
                scalar("SELECT sum(xG) FROM players")
                - scalar("SELECT sum(Logistic) FROM shots")
            )
            < 1e-6
        )
        assert scalar("SELECT count(*) FROM players WHERE minutes<=0") == 0
