from src.models.team import Team


def test_team_from_json():

    data = {
        "team": {
            "id": 1334,
            "name": "Bristol Rovers",
            "code": "BRI",
            "country": "England",
            "founded": 1883,
            "national": False,
            "logo": None,
        }
    }

    team = Team.from_json(data)

    assert team.team_id == 1334
    assert team.name == "Bristol Rovers"
    assert team.code == "BRI"
    assert team.country == "England"
    assert team.founded == 1883
    assert team.national is False
    assert team.logo is None