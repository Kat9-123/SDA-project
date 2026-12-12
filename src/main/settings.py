# These values are used for the random point generation
# which is then used to calculate the average temperature
# of a municipality

# Speaks for itself
MUNICIPALITY_POINTS_PER_SQUARED_KM = 0.1

# Some municipalities have small loose polygons (e.g. Baarle-Nassau),
# for which the points per square KM * area is < 1, so it is possible
# to set a minimum
MUNICIPALITY_MIN_POINTS_PER_POLYGON = 1

# A random distributed sampling algorithm is used. The amount of randomly
# generated points is the area * points per square KM * this constant
MUNICIPALITY_RANDOM_POINTS_SAMPLING_FACTOR = 50

# Only used for this random point generation
MUNICIPALITY_RANDOM_POINTS_SAMPLING_SEED = 105321

# Adds a ring inside the polygon boundaries where points cannot generate,
# giving more representative points. Polygons that have no area after
# applying the buffer are ignored
MUNICIPALITY_RANDOM_POINTS_SAMPLING_BUFFER_ZONE_METERS = 250

# Only greenery data for the listed municipalities is loaded.
# Leave empty to get all municipalities
DATASET_SELECTED_MUNICIPALITIES = {
    "Amsterdam",
    "Utrecht",
    "Purmerend",
    "Zwolle",
}