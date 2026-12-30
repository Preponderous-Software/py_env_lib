import uuid
from unittest.mock import MagicMock
from src.location import Location
from src.entity import Entity

# test initializing location
def test_initialization():
    location = Location(0, 0)
    assert location.id != None
    assert location.x == 0
    assert location.y == 0

def test_initialization_has_no_entities():
    location = Location(0, 0)
    assert location.getEntities() == {}

def test_initialization_assigns_distinct_ids():
    first = Location(0, 0)
    second = Location(0, 0)
    assert first.getID() != second.getID()

def test_initialization_assigns_a_uuid():
    location = Location(0, 0)
    assert isinstance(location.getID(), uuid.UUID)

# test getters
def test_getters():
    location = Location(0, 0)
    assert location.getID() != None
    assert location.getX() == 0
    assert location.getY() == 0

def test_getters_with_distinct_coordinates():
    location = Location(3, 7)
    assert location.getX() == 3
    assert location.getY() == 7

# test getting number of entities
def test_getNumEntities():
    location = Location(0, 0)
    assert location.getNumEntities() == 0

def test_getNumEntities_counts_multiple_entities():
    location = Location(0, 0)
    location.addEntity(Entity("first"))
    location.addEntity(Entity("second"))
    location.addEntity(Entity("third"))
    assert location.getNumEntities() == 3

# test adding entity
def test_addEntity(monkeypatch):
    isEntityPresent = MagicMock(return_value=False)
    setLocationID = MagicMock()
    monkeypatch.setattr(Location, "isEntityPresent", isEntityPresent)
    monkeypatch.setattr(Entity, "setLocationID", setLocationID)

    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    assert location.getNumEntities() == 1

    # test that isEntityPresent was called
    isEntityPresent.assert_called_once_with(entity)

    # test that setLocationID was called
    setLocationID.assert_called_once_with(location.getID())

def test_addEntity_sets_only_the_location_id():
    location = Location(0, 0)
    entity = Entity("test")

    location.addEntity(entity)
    assert entity.getLocationID() == location.getID()
    assert entity.getGridID() == -1
    assert entity.getEnvironmentID() == -1

# test removing entity
def test_removeEntity(monkeypatch):
    setLocationID = MagicMock()
    monkeypatch.setattr(Location, "isEntityPresent", MagicMock(return_value=False))
    monkeypatch.setattr(Entity, "setLocationID", setLocationID)

    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)

    isEntityPresent = MagicMock(return_value=True)
    monkeypatch.setattr(Location, "isEntityPresent", isEntityPresent)
    location.removeEntity(entity)
    assert location.getNumEntities() == 0

    # test that isEntityPresent was called
    isEntityPresent.assert_called_once_with(entity)

    # test that setLocationID was called
    setLocationID.assert_called()

def test_removeEntity_clears_location_id():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    assert entity.getLocationID() == location.getID()

    location.removeEntity(entity)
    assert entity.getLocationID() == -1

def test_removeEntity_not_present_preserves_location_id():
    occupiedLocation = Location(0, 0)
    otherLocation = Location(1, 1)
    entity = Entity("test")
    occupiedLocation.addEntity(entity)

    otherLocation.removeEntity(entity)
    assert entity.getLocationID() == occupiedLocation.getID()

def test_removeEntity_leaves_other_entities():
    location = Location(0, 0)
    removed = Entity("removed")
    kept = Entity("kept")
    location.addEntity(removed)
    location.addEntity(kept)

    location.removeEntity(removed)
    assert location.getNumEntities() == 1
    assert location.isEntityPresent(kept) == True
    assert kept.getLocationID() == location.getID()

def test_addEntity_after_removal():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    location.removeEntity(entity)

    location.addEntity(entity)
    assert location.getNumEntities() == 1
    assert entity.getLocationID() == location.getID()

# test checking if entity is present
def test_isEntityPresent():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    assert location.getNumEntities() == 1
    assert location.isEntityPresent(entity) == True

def test_isEntityPresent_not_present():
    location = Location(0, 0)
    entity = Entity("test")
    assert location.isEntityPresent(entity) == False

def test_isEntityPresent_after_removal():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    location.removeEntity(entity)
    assert location.isEntityPresent(entity) == False

# test getting entities
def test_getEntities(monkeypatch):
    monkeypatch.setattr(Location, "isEntityPresent", MagicMock(return_value=False))
    monkeypatch.setattr(Entity, "setLocationID", MagicMock())

    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    assert len(location.getEntities()) == 1

def test_getEntities_is_keyed_by_entity_id():
    location = Location(0, 0)
    first = Entity("first")
    second = Entity("second")
    location.addEntity(first)
    location.addEntity(second)
    assert location.getEntities() == {first.getID(): first, second.getID(): second}

def test_getEntityById_after_removal():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    location.removeEntity(entity)
    assert location.getEntity(entity.getID()) == None

def test_getEntityById():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    retrievedEntity = location.getEntity(entity.getID())
    assert retrievedEntity == entity

def test_getEntityById_not_present():
    location = Location(0, 0)
    entity = Entity("test")
    retrievedEntity = location.getEntity(entity.getID())
    assert retrievedEntity == None

def test_getEntityById_not_present_warns(capsys):
    location = Location(0, 0)
    entity = Entity("test")
    capsys.readouterr()

    location.getEntity(entity.getID())
    assert capsys.readouterr().out == "Warning: An entity was not present when attempting to retrieve it from a location.\n"

def test_getEntityById_is_silent(capsys):
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    capsys.readouterr()

    location.getEntity(entity.getID())
    assert capsys.readouterr().out == ""

# test warnings when adding and removing entities
def test_addEntity_already_present_is_not_duplicated():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)

    location.addEntity(entity)
    assert location.getNumEntities() == 1
    assert entity.getLocationID() == location.getID()

def test_addEntity_already_present_warns(capsys):
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    capsys.readouterr()

    location.addEntity(entity)
    assert capsys.readouterr().out == "Warning: An entity was already present when attempting to add it to a location.\n"

def test_addEntity_is_silent(capsys):
    location = Location(0, 0)
    entity = Entity("test")
    capsys.readouterr()

    location.addEntity(entity)
    assert capsys.readouterr().out == ""

def test_removeEntity_not_present_warns(capsys):
    location = Location(0, 0)
    entity = Entity("test")
    capsys.readouterr()

    location.removeEntity(entity)
    assert capsys.readouterr().out == "Warning: An entity was not present when attempting to remove it from a location.\n"

def test_removeEntity_is_silent(capsys):
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    capsys.readouterr()

    location.removeEntity(entity)
    assert capsys.readouterr().out == ""

# test an entity held by more than one location
def test_addEntity_to_a_second_location_leaves_it_in_the_first():
    first = Location(0, 0)
    second = Location(1, 1)
    entity = Entity("test")
    first.addEntity(entity)

    second.addEntity(entity)
    assert first.isEntityPresent(entity) == True
    assert second.isEntityPresent(entity) == True
    assert entity.getLocationID() == second.getID()

def test_removeEntity_from_the_earlier_location_preserves_location_id():
    first = Location(0, 0)
    second = Location(1, 1)
    entity = Entity("test")
    first.addEntity(entity)
    second.addEntity(entity)

    first.removeEntity(entity)
    assert first.isEntityPresent(entity) == False
    assert second.isEntityPresent(entity) == True
    assert entity.getLocationID() == second.getID()

def test_removeEntity_from_the_later_location_clears_location_id():
    first = Location(0, 0)
    second = Location(1, 1)
    entity = Entity("test")
    first.addEntity(entity)
    second.addEntity(entity)

    second.removeEntity(entity)
    assert first.isEntityPresent(entity) == True
    assert second.isEntityPresent(entity) == False
    assert entity.getLocationID() == -1

# test changing the ID of an entity held by a location
def test_entity_setID_leaves_the_entity_under_its_original_id():
    location = Location(0, 0)
    entity = Entity("test")
    originalID = entity.getID()
    location.addEntity(entity)

    entity.setID("new-entity-id")
    assert location.isEntityPresent(entity) == False
    assert location.getNumEntities() == 1
    assert location.getEntity(originalID) is entity
    assert location.getEntity("new-entity-id") == None

def test_removeEntity_after_entity_setID_leaves_the_entity_held(capsys):
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    entity.setID("new-entity-id")

    location.removeEntity(entity)
    assert capsys.readouterr().out == "Warning: An entity was not present when attempting to remove it from a location.\n"
    assert location.getNumEntities() == 1
    assert entity.getLocationID() == location.getID()

def test_addEntity_after_entity_setID_holds_the_entity_under_both_ids():
    location = Location(0, 0)
    entity = Entity("test")
    originalID = entity.getID()
    location.addEntity(entity)
    entity.setID("new-entity-id")

    location.addEntity(entity)
    assert location.getNumEntities() == 2
    assert location.getEntity(originalID) is entity
    assert location.getEntity("new-entity-id") is entity

# test the dictionary that a location returns
def test_adding_through_getEntities_holds_the_entity_without_setting_its_location_id():
    location = Location(0, 0)
    entity = Entity("test")

    location.getEntities()[entity.getID()] = entity
    assert location.getNumEntities() == 1
    assert location.isEntityPresent(entity) == True
    assert location.getEntity(entity.getID()) is entity
    assert entity.getLocationID() == -1

def test_removing_through_getEntities_leaves_the_location_id_set():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)

    del location.getEntities()[entity.getID()]
    assert location.isEntityPresent(entity) == False
    assert entity.getLocationID() == location.getID()

# test looking up an entity by the string form of its ID
def test_getEntityById_with_the_string_form_of_the_id_returns_None(capsys):
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    capsys.readouterr()

    assert location.getEntity(str(entity.getID())) == None
    assert capsys.readouterr().out == "Warning: An entity was not present when attempting to retrieve it from a location.\n"
    assert location.getEntity(entity.getID()) is entity

def test_addEntity_sets_the_location_id_to_the_locations_uuid_not_its_string_form():
    location = Location(0, 0)
    entity = Entity("test")
    location.addEntity(entity)
    assert isinstance(entity.getLocationID(), uuid.UUID)
    assert entity.getLocationID() != str(location.getID())