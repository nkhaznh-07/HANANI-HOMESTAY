from xml.etree import ElementTree
from test_core import env, day


def test_local_ui_assets(env):
    client, _, _ = env
    home = client.get('/')
    assert home.status_code == 200 and 'Wine Collection 0.2.3' in home.text
    for name in ['hero', 'garden', 'pine', 'double', 'family', 'double-pine', 'family-pine', 'brand']:
        response = client.get('/static/images/' + name + '.svg')
        assert response.status_code == 200
        assert 'image/svg+xml' in response.headers['content-type']
        assert ElementTree.fromstring(response.content).tag.endswith('svg')
    css = client.get('/static/style.css?v=023')
    assert css.status_code == 200 and '--wine:#721f36' in css.text
    assert client.get('/static/app.js?v=023').status_code == 200


def test_room_image_field_and_existing_seed(env):
    client, _, db = env
    query = dict(check_in=day(), check_out=day(1), guests=1)
    before = client.get('/api/availability', params=query).json()
    assert len(before) == 85 and all('room_image' in room for room in before)
    from app.db import run
    with db.tx(True) as c:
        run(c, 'UPDATE room_types SET image=:image WHERE id=:id', image='/static/images/catalog/HA-NOI/HN01/ROOMS/SMALL/01.jpg', id='demo-hanoi-double')
    after = client.get('/api/availability', params=query).json()
    assert len(after) == len(before)
    assert all(room['room_image'] == '/static/images/catalog/HA-NOI/HN01/ROOMS/SMALL/01.jpg' for room in after if room['room_type_id']=='demo-hanoi-double')
