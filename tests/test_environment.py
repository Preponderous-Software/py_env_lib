import datetime
import uuid
from unittest.mock import MagicMock
from src.environment import Environment
from src.grid import Grid
from src.entity import Entity
from src.location import Location

NORMAL_SIZE=10
LARGE_SIZE=100
RECT_COLUMNS=3
RECT_ROWS=5

# test initializing environment
def test_initialization():
    environment = Environment("test", NORMAL_SIZE)
    assert environment.id != None
    assert environment.name == "test"
    assert environment.grid != None
    assert environment.creationDate != None

def test_initializing_large_environment():
    environment = Environment("large test", LARGE_SIZE)
    assert environment.id != None
    assert environment.name == "large test"
    assert environment.grid != None
    assert environment.creationDate != None

def test_initialization_creates_a_square_grid_of_the_given_size():
    environment = Environment("test", NORMAL_SIZE)
    assert environment.getGrid().getColumns() == NORMAL_SIZE
    assert environment.getGrid().getRows() == NORMAL_SIZE
    assert environment.getGrid().getSize() == NORMAL_SIZE * NORMAL_SIZE

def test_initialization_assigns_distinct_ids():
    environment = Environment("test", NORMAL_SIZE)
    otherEnvironment = Environment("test", NORMAL_SIZE)
    assert environment.getID() != otherEnvironment.getID()
    assert environment.getGrid().getID() != otherEnvironment.getGrid().getID()

def test_initialization_assigns_a_uuid():
    environment = Environment("test", NORMAL_SIZE)
    assert isinstance(environment.getID(), uuid.UUID)

def test_initialization_records_creation_date_as_datetime():
    before = datetime.datetime.now()
    environment = Environment("test", NORMAL_SIZE)
    after = datetime.datetime.now()
    assert isinstance(environment.getCreationDate(), datetime.datetime)
    assert before <= environment.getCreationDate() <= after

# test getters
def test_getters():
    environment = Environment("test", NORMAL_SIZE)
    assert environment.getID() != None
    assert environment.getName() == "test"
    assert environment.getGrid() != None
    assert environment.getCreationDate() != None

# test setters
def test_setters():
    environment = Environment("test", NORMAL_SIZE)
    environment.setID(1)
    assert environment.getID() == 1
    environment.setName("test2")
    assert environment.getName() == "test2"
    environment.setCreationDate("test3")
    assert environment.getCreationDate() == "test3"
    environment.setGrid(Grid(NORMAL_SIZE, NORMAL_SIZE))
    assert environment.getGrid() != None

def test_setGrid_replaces_the_grid():
    environment = Environment("test", NORMAL_SIZE)
    grid = Grid(RECT_COLUMNS, RECT_ROWS)
    environment.setGrid(grid)
    assert environment.getGrid() is grid
    assert environment.getGrid().getSize() == RECT_COLUMNS * RECT_ROWS

def test_addEntity_after_setGrid_uses_the_new_grid():
    environment = Environment("test", NORMAL_SIZE)
    originalGrid = environment.getGrid()
    grid = Grid(RECT_COLUMNS, RECT_ROWS)
    environment.setGrid(grid)
    entity = Entity("test")

    environment.addEntity(entity)
    assert grid.isEntityPresent(entity) == True
    assert originalGrid.isEntityPresent(entity) == False
    assert entity.getGridID() == grid.getID()
    assert entity.getEnvironmentID() == environment.getID()

def test_setGrid_leaves_a_held_entity_in_the_replaced_grid():
    environment = Environment("test", NORMAL_SIZE)
    originalGrid = environment.getGrid()
    entity = Entity("test")
    environment.addEntity(entity)

    environment.setGrid(Grid(NORMAL_SIZE, NORMAL_SIZE))
    assert environment.isEntityPresent(entity) == False
    assert environment.getNumEntities() == 0
    assert environment.getEntity(entity.getID()) == None
    assert originalGrid.isEntityPresent(entity) == True

def test_removeEntity_after_setGrid_preserves_containment_ids():
    environment = Environment("test", NORMAL_SIZE)
    originalGrid = environment.getGrid()
    entity = Entity("test")
    environment.addEntity(entity)
    environment.setGrid(Grid(NORMAL_SIZE, NORMAL_SIZE))

    environment.removeEntity(entity)
    assert originalGrid.isEntityPresent(entity) == True
    assert entity.getEnvironmentID() == environment.getID()
    assert entity.getGridID() == originalGrid.getID()

def test_setID_applies_only_to_entities_added_afterwards():
    environment = Environment("test", NORMAL_SIZE)
    originalID = environment.getID()
    earlier = Entity("earlier")
    later = Entity("later")
    environment.addEntity(earlier)

    environment.setID("new-environment-id")
    environment.addEntity(later)
    assert earlier.getEnvironmentID() == originalID
    assert later.getEnvironmentID() == "new-environment-id"
    assert environment.isEntityPresent(earlier) == True
    assert environment.isEntityPresent(later) == True

def test_removeEntity_after_setID_clears_environment_id():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    environment.setID("new-environment-id")

    environment.removeEntity(entity)
    assert entity.getEnvironmentID() == -1
    assert environment.isEntityPresent(entity) == False

def test_removeEntity_after_entity_setID_preserves_containment_ids(capsys):
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    entity.setID("new-entity-id")

    environment.removeEntity(entity)
    assert capsys.readouterr().out == ""
    assert environment.getNumEntities() == 1
    assert entity.getEnvironmentID() == environment.getID()
    assert entity.getGridID() == environment.getGrid().getID()

# test adding entities
def test_addEntity_sets_containment_ids():
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")

    # execute
    environment.addEntity(entity)

    # verify
    assert environment.isEntityPresent(entity) == True
    assert entity.getEnvironmentID() == environment.getID()
    assert entity.getGridID() == environment.getGrid().getID()

def test_addEntity_to_an_environment_with_no_locations_preserves_containment_ids():
    # prepare
    environment = Environment("empty", 0)
    entity = Entity("test")

    # execute
    environment.addEntity(entity)

    # verify
    assert environment.isEntityPresent(entity) == False
    assert environment.getNumEntities() == 0
    assert entity.getEnvironmentID() == -1
    assert entity.getGridID() == -1

def test_addEntityToLocation_sets_containment_ids():
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    location = environment.getGrid().getFirstLocation()

    # execute
    environment.addEntityToLocation(entity, location)

    # verify
    assert environment.isEntityPresent(entity) == True
    assert entity.getEnvironmentID() == environment.getID()
    assert entity.getGridID() == environment.getGrid().getID()
    assert entity.getLocationID() == location.getID()

def test_addEntityToLocation_not_in_grid_preserves_containment_ids():
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    location = Location(NORMAL_SIZE + 1, NORMAL_SIZE + 1)

    # execute
    environment.addEntityToLocation(entity, location)

    # verify
    assert environment.isEntityPresent(entity) == False
    assert entity.getEnvironmentID() == -1
    assert entity.getGridID() == -1
    assert entity.getLocationID() == -1

def test_addEntity_delegates_to_grid():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    grid.isEntityPresent.return_value = True
    environment.setGrid(grid)
    entity = Entity("test")

    environment.addEntity(entity)
    grid.addEntity.assert_called_once_with(entity)
    grid.isEntityPresent.assert_called_once_with(entity)
    assert entity.getEnvironmentID() == environment.getID()

def test_addEntity_rejected_by_grid_preserves_environment_id():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    grid.isEntityPresent.return_value = False
    environment.setGrid(grid)
    entity = Entity("test")

    environment.addEntity(entity)
    grid.addEntity.assert_called_once_with(entity)
    assert entity.getEnvironmentID() == -1

def test_addEntityToLocation_delegates_to_grid():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    grid.isEntityPresent.return_value = True
    environment.setGrid(grid)
    entity = Entity("test")
    location = MagicMock()

    environment.addEntityToLocation(entity, location)
    grid.addEntityToLocation.assert_called_once_with(entity, location)
    grid.isEntityPresent.assert_called_once_with(entity)
    assert entity.getEnvironmentID() == environment.getID()

def test_addEntityToLocation_rejected_by_grid_preserves_environment_id():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    grid.isEntityPresent.return_value = False
    environment.setGrid(grid)
    entity = Entity("test")
    location = MagicMock()

    environment.addEntityToLocation(entity, location)
    grid.addEntityToLocation.assert_called_once_with(entity, location)
    assert entity.getEnvironmentID() == -1

def test_addEntity_already_held_by_the_grid_sets_environment_id():
    environment = Environment("test", 1)
    entity = Entity("test")
    environment.getGrid().addEntity(entity)

    environment.addEntity(entity)
    assert environment.getNumEntities() == 1
    assert entity.getEnvironmentID() == environment.getID()

def test_addEntityToLocation_not_in_grid_sets_environment_id_of_an_entity_already_held_by_the_grid():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.getGrid().addEntity(entity)
    placedLocationId = entity.getLocationID()
    location = Location(NORMAL_SIZE + 1, NORMAL_SIZE + 1)

    environment.addEntityToLocation(entity, location)
    assert location.isEntityPresent(entity) == False
    assert entity.getLocationID() == placedLocationId
    assert entity.getEnvironmentID() == environment.getID()

# test removing entities
def test_removeEntity_clears_containment_ids():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    assert entity.getEnvironmentID() == environment.getID()

    environment.removeEntity(entity)
    assert environment.isEntityPresent(entity) == False
    assert entity.getEnvironmentID() == -1
    assert entity.getGridID() == -1
    assert entity.getLocationID() == -1

def test_removeEntity_not_present_preserves_containment_ids():
    occupiedEnvironment = Environment("test", NORMAL_SIZE)
    otherEnvironment = Environment("other test", NORMAL_SIZE)
    entity = Entity("test")
    occupiedEnvironment.addEntity(entity)

    otherEnvironment.removeEntity(entity)
    assert occupiedEnvironment.isEntityPresent(entity) == True
    assert entity.getEnvironmentID() == occupiedEnvironment.getID()
    assert entity.getGridID() == occupiedEnvironment.getGrid().getID()

def test_removeEntity_delegates_to_grid():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    grid.isEntityPresent.return_value = True
    environment.setGrid(grid)
    entity = Entity("test")
    entity.setEnvironmentID(environment.getID())

    environment.removeEntity(entity)
    grid.removeEntity.assert_called_once_with(entity)
    assert entity.getEnvironmentID() == -1

def test_removeEntity_not_present_does_not_call_grid_removeEntity():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    grid.isEntityPresent.return_value = False
    environment.setGrid(grid)
    entity = Entity("test")
    entity.setEnvironmentID("sentinel")

    environment.removeEntity(entity)
    grid.isEntityPresent.assert_called_once_with(entity)
    grid.removeEntity.assert_not_called()
    assert entity.getEnvironmentID() == "sentinel"

def test_addEntity_after_removal_restores_containment_ids():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    environment.removeEntity(entity)

    environment.addEntity(entity)
    assert environment.isEntityPresent(entity) == True
    assert environment.getNumEntities() == 1
    assert entity.getEnvironmentID() == environment.getID()
    assert entity.getGridID() == environment.getGrid().getID()
    assert entity.getLocationID() != -1

def test_moving_an_entity_between_environments():
    environment = Environment("test", NORMAL_SIZE)
    otherEnvironment = Environment("other test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)

    environment.removeEntity(entity)
    otherEnvironment.addEntity(entity)
    assert environment.isEntityPresent(entity) == False
    assert otherEnvironment.isEntityPresent(entity) == True
    assert entity.getEnvironmentID() == otherEnvironment.getID()
    assert entity.getGridID() == otherEnvironment.getGrid().getID()

def test_addEntity_to_a_second_environment_leaves_it_in_the_first():
    environment = Environment("test", NORMAL_SIZE)
    otherEnvironment = Environment("other test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)

    otherEnvironment.addEntity(entity)
    assert environment.isEntityPresent(entity) == True
    assert otherEnvironment.isEntityPresent(entity) == True
    assert entity.getEnvironmentID() == otherEnvironment.getID()
    assert entity.getGridID() == otherEnvironment.getGrid().getID()

def test_removeEntity_from_the_earlier_environment_preserves_the_later_location_id():
    environment = Environment("test", NORMAL_SIZE)
    otherEnvironment = Environment("other test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    otherEnvironment.addEntity(entity)

    laterLocationID = entity.getLocationID()
    environment.removeEntity(entity)
    assert environment.isEntityPresent(entity) == False
    assert otherEnvironment.isEntityPresent(entity) == True
    assert entity.getEnvironmentID() == -1
    assert entity.getGridID() == -1
    assert entity.getLocationID() == laterLocationID

def test_removing_through_the_grid_preserves_environment_id():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)

    environment.getGrid().removeEntity(entity)
    assert environment.isEntityPresent(entity) == False
    assert entity.getEnvironmentID() == environment.getID()
    assert entity.getGridID() == -1
    assert entity.getLocationID() == -1

def test_removing_through_the_location_preserves_environment_and_grid_ids():
    environment = Environment("test", NORMAL_SIZE)
    grid = environment.getGrid()
    entity = Entity("test")
    environment.addEntity(entity)

    grid.getLocation(entity.getLocationID()).removeEntity(entity)
    assert environment.isEntityPresent(entity) == False
    assert entity.getEnvironmentID() == environment.getID()
    assert entity.getGridID() == grid.getID()
    assert entity.getLocationID() == -1

def test_addEntityToLocation_from_another_environments_grid_preserves_containment_ids():
    environment = Environment("test", NORMAL_SIZE)
    otherEnvironment = Environment("other test", NORMAL_SIZE)
    entity = Entity("test")
    location = otherEnvironment.getGrid().getFirstLocation()

    environment.addEntityToLocation(entity, location)
    assert environment.isEntityPresent(entity) == False
    assert otherEnvironment.isEntityPresent(entity) == False
    assert entity.getEnvironmentID() == -1
    assert entity.getGridID() == -1
    assert entity.getLocationID() == -1

# test checking if entity is present
def test_isEntityPresent_delegates_to_grid():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    grid.isEntityPresent.return_value = True
    environment.setGrid(grid)
    entity = Entity("test")

    assert environment.isEntityPresent(entity) == True
    grid.isEntityPresent.assert_called_once_with(entity)

def test_isEntityPresent_after_adding_an_entity():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    assert environment.isEntityPresent(entity) == True

def test_isEntityPresent_not_present():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    assert environment.isEntityPresent(entity) == False

def test_isEntityPresent_in_another_environment():
    occupiedEnvironment = Environment("test", NORMAL_SIZE)
    otherEnvironment = Environment("other test", NORMAL_SIZE)
    entity = Entity("test")
    occupiedEnvironment.addEntity(entity)
    assert otherEnvironment.isEntityPresent(entity) == False

# test getting entities
def test_getting_entity_by_id():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    assert environment.getEntity(entity.getID()) == entity

def test_getting_entity_by_id_not_present():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    assert environment.getEntity(entity.getID()) == None

def test_getting_entity_by_id_after_removal():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)

    environment.removeEntity(entity)
    assert environment.getEntity(entity.getID()) == None

def test_getting_entity_by_id_in_another_environment():
    occupiedEnvironment = Environment("test", NORMAL_SIZE)
    otherEnvironment = Environment("other test", NORMAL_SIZE)
    entity = Entity("test")
    occupiedEnvironment.addEntity(entity)
    assert otherEnvironment.getEntity(entity.getID()) == None

def test_getting_entity_by_id_delegates_to_grid():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    entity = Entity("test")
    grid.getEntity.return_value = entity
    environment.setGrid(grid)

    assert environment.getEntity(entity.getID()) == entity
    grid.getEntity.assert_called_once_with(entity.getID())

# test counting entities
def test_getNumEntities_counts_added_entities():
    environment = Environment("test", NORMAL_SIZE)
    for i in range(3):
        environment.addEntity(Entity("test" + str(i)))
    assert environment.getNumEntities() == 3

def test_getNumEntities_after_removing_an_entity():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    otherEntity = Entity("other test")
    environment.addEntity(entity)
    environment.addEntity(otherEntity)

    environment.removeEntity(entity)
    assert environment.getNumEntities() == 1

def test_getNumEntities_delegates_to_grid():
    environment = Environment("test", NORMAL_SIZE)
    grid = MagicMock()
    grid.getNumEntities.return_value = 7
    environment.setGrid(grid)
    assert environment.getNumEntities() == 7
    grid.getNumEntities.assert_called_once_with()

# test warnings when adding, removing and retrieving entities
def test_addEntity_is_silent(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    capsys.readouterr()

    # execute
    environment.addEntity(entity)

    # verify
    assert capsys.readouterr().out == ""

def test_addEntity_to_an_environment_with_no_locations_warns(capsys):
    # prepare
    environment = Environment("empty", 0)
    entity = Entity("test")
    capsys.readouterr()

    # execute
    environment.addEntity(entity)

    # verify
    assert capsys.readouterr().out == "Warning: A grid had no locations when attempting to add an entity to it.\n"

def test_addEntityToLocation_is_silent(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    location = environment.getGrid().getFirstLocation()
    capsys.readouterr()

    # execute
    environment.addEntityToLocation(entity, location)

    # verify
    assert capsys.readouterr().out == ""

def test_addEntityToLocation_not_in_grid_warns(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    location = Location(NORMAL_SIZE + 1, NORMAL_SIZE + 1)
    capsys.readouterr()

    # execute
    environment.addEntityToLocation(entity, location)

    # verify
    assert capsys.readouterr().out == "Warning: A location was not present when attempting to add an entity to it in a grid.\n"

def test_addEntityToLocation_already_present_warns(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    location = environment.getGrid().getFirstLocation()
    environment.addEntityToLocation(entity, location)
    capsys.readouterr()

    # execute
    environment.addEntityToLocation(entity, location)

    # verify
    assert capsys.readouterr().out == "Warning: An entity was already present when attempting to add it to a location.\n"
    assert environment.getNumEntities() == 1

def test_removeEntity_is_silent(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    capsys.readouterr()

    # execute
    environment.removeEntity(entity)

    # verify
    assert capsys.readouterr().out == ""

def test_removeEntity_not_present_is_silent(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    capsys.readouterr()

    # execute
    environment.removeEntity(entity)

    # verify
    assert capsys.readouterr().out == ""

def test_isEntityPresent_not_present_is_silent(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    capsys.readouterr()

    # execute
    environment.isEntityPresent(entity)

    # verify
    assert capsys.readouterr().out == ""

def test_getting_entity_by_id_is_silent(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    capsys.readouterr()

    # execute
    environment.getEntity(entity.getID())

    # verify
    assert capsys.readouterr().out == ""

def test_getting_entity_by_id_not_present_is_silent(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    capsys.readouterr()

    # execute
    environment.getEntity(entity.getID())

    # verify
    assert capsys.readouterr().out == ""

# test printing info
def test_printInfo_output(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    environment.setID(1)
    environment.setCreationDate("date")
    grid = MagicMock()
    grid.getNumEntities.return_value = 2
    grid.getSize.return_value = 100
    grid.getID.return_value = 3
    environment.setGrid(grid)

    # execute
    environment.printInfo()

    # verify
    assert capsys.readouterr().out == (
        "--------------\n"
        "test\n"
        "--------------\n"
        "Num entities:  2\n"
        "Num locations:  100\n"
        "Creation Date:  date\n"
        "ID:  1\n"
        "Grid ID:  3\n"
        "\n\n"
    )

def test_printInfo_output_reflects_a_real_grid(capsys):
    # prepare
    environment = Environment("test", NORMAL_SIZE)
    environment.addEntity(Entity("test"))

    # execute
    environment.printInfo()

    # verify
    output = capsys.readouterr().out
    assert "Num entities:  1\n" in output
    assert "Num locations:  " + str(NORMAL_SIZE * NORMAL_SIZE) + "\n" in output
    assert "Grid ID:  " + str(environment.getGrid().getID()) + "\n" in output

# test the IDs an environment looks up by and records
def test_getting_entity_by_the_string_form_of_its_id_returns_None():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    assert environment.getEntity(str(entity.getID())) == None
    assert environment.getEntity(entity.getID()) is entity

def test_addEntity_sets_containment_ids_to_uuids():
    environment = Environment("test", NORMAL_SIZE)
    entity = Entity("test")
    environment.addEntity(entity)
    assert isinstance(entity.getEnvironmentID(), uuid.UUID)
    assert isinstance(entity.getGridID(), uuid.UUID)
    assert isinstance(entity.getLocationID(), uuid.UUID)
