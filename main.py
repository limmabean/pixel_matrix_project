import orjson
import csv
#### Could optimize with pandas but with ~5000 items, I don't think necessary
# Get relevant routes from relevant_routes.json

def main():
    print("Hello World!")
    relevant_routes = {}
    with open("relevant_routes.json", "rb") as relevant_routes_json:
        relevant_routes = orjson.loads(relevant_routes_json.read())
    relevant_routes_json.close()

    # Get all existing routes from static LA Metro found here: https://gitlab.com/LACMTA/gtfs_bus and https://gitlab.com/LACMTA/gtfs_rail
    all_existing_routes = {
        "all_existing_bus_routes": [],
        "all_existing_rail_routes": []
    }

    #### Possible to automate this, but for now I lack permissions through the API
    with open('bus_routes[8-8-23].csv', newline='') as bus_routes_csv:
        all_existing_routes["all_existing_bus_routes"] = list(csv.reader(bus_routes_csv, delimiter=','))
    bus_routes_csv.close()

    with open('rail_routes[6-20-23].csv', newline='') as rail_routes_csv:
        all_existing_routes["all_existing_rail_routes"] = list(csv.reader(rail_routes_csv, delimiter=','))
    rail_routes_csv.close()

    relevant_trips = {
        "relevant_bus_trips": [],
        "relevant_rail_trips": []
    }

    ## Check whether routes are in relevant routes and add information
    for relevant_bus_route in relevant_routes['relevant_bus_routes']:
        for existing_route in all_existing_routes["all_existing_bus_routes"]:
            if existing_route[1] == relevant_bus_route:
                relevant_trips["relevant_bus_trips"].append({
                    "route_id": existing_route[0],
                    "route_num": existing_route[1],
                    "route_long_name": existing_route[2],
                    "route_desc": existing_route[3],
                    "route_type": "Bus"
                })

    for relevant_rail_route in relevant_routes['relevant_rail_routes']:
        for existing_route in all_existing_routes["all_existing_rail_routes"]:
            if existing_route[2] == relevant_rail_route:
                if existing_route[4] == '1':
                    relevant_trips["relevant_rail_trips"].append({
                        "route_id": existing_route[0],
                        "route_long_name": existing_route[2],
                        "route_color": existing_route[5],
                        "route_text_color": existing_route[6],
                        "route_type": "Heavy Rail"
                    })
                if existing_route[4] == '0':
                    relevant_trips["relevant_rail_trips"].append({
                        "route_id": existing_route[0],
                        "route_long_name": existing_route[2],
                        "route_color": existing_route[5],
                        "route_text_color": existing_route[6],
                        "route_type": "Light Rail"
                    })

    #[DEV] Get test trip updates from example file 
    trip_updates = {
        'bus_trip_updates': {},
        'rail_trip_updates': {}
    }
    with open("bus_trip_updates_example.json", "rb") as bus_trip_updates_test:
        trip_updates['bus_trip_updates'] = orjson.loads(bus_trip_updates_test.read())['entity']
    bus_trip_updates_test.close()
    with open("rail_trip_updates_example.json", "rb") as rail_trip_updates_test:
        trip_updates['rail_trip_updates'] = orjson.loads(rail_trip_updates_test.read())['entity']
    rail_trip_updates_test.close()

    # Find all the relevant trip updates
    relevant_trip_updates = {
        'bus_trip_updates': {},
        'rail_trip_updates': {}
    }
    for relevant_bus_trip in relevant_trips['relevant_bus_trips']:
        relevant_trip_updates['bus_trip_updates'][relevant_bus_trip['route_num']] = {
            "bus_info": relevant_bus_trip,
            "relevant_trips": []
        }
        for bus_trip_update in trip_updates['bus_trip_updates']:
            if relevant_bus_trip['route_id'] == bus_trip_update['tripUpdate']['trip']['routeId']:
                if bus_trip_update['tripUpdate']['trip']['scheduleRelationship'] == "SCHEDULED":
                    relevant_trip_updates['bus_trip_updates'][relevant_bus_trip['route_num']]['relevant_trips'].append(bus_trip_update['tripUpdate']['trip'])

    print("End")

if __name__ == "__main__":
    main()
