def check_date_range(start, end, start_field, end_field, label):
    if start and end and end < start:
        return {end_field: f"La date de fin ({label}) doit être postérieure ou égale à la date de début."}
    return {}


def check_destination_in_trip(trip, arrival, departure):
    errors = {}
    if not trip:
        return errors
    if arrival and trip.start_date and arrival < trip.start_date:
        errors["arrival_date"] = "L'arrivée ne peut pas précéder le début du voyage."
    if departure and trip.end_date and departure > trip.end_date:
        errors["departure_date"] = "Le départ ne peut pas dépasser la fin du voyage."
    return errors


def check_activity_in_destination(destination, date):
    if not destination or not date:
        return {}
    if date < destination.arrival_date or date > destination.departure_date:
        return {
            "date": (
                f"La date de l'activité doit être comprise entre le {destination.arrival_date} "
                f"et le {destination.departure_date}."
            )
        }
    return {}


def check_trip_contains_children(trip, start, end):
    if not trip.pk or not start or not end:
        return {}
    outside = trip.destinations.exclude(arrival_date__gte=start, departure_date__lte=end)
    if outside.exists():
        names = ", ".join(outside.values_list("city", flat=True))
        return {"start_date": f"Ces destinations sortiraient des dates du voyage : {names}."}
    return {}


def check_destination_contains_activities(destination, arrival, departure):
    if not destination.pk or not arrival or not departure:
        return {}
    outside = destination.activities.exclude(date__gte=arrival, date__lte=departure)
    if outside.exists():
        names = ", ".join(outside.values_list("name", flat=True))
        return {"arrival_date": f"Ces activités sortiraient des dates de la destination : {names}."}
    return {}
