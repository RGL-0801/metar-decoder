import pandas as pd

def get_temp(temp_token):
    temp_dictionary = {"temperature": None, "dew_point": None}
    temperature_split = temp_token.split("/")
    if "M" in temperature_split[0]:
        temperature = int(temperature_split[0][1:]) * -1
    else:
        temperature = int(temperature_split[0])
    dew_point = temperature_split[1]
    if dew_point == "":
        dew_point = None
    elif "M" in temperature_split[1]:
        dew_point = int(temperature_split[1][1:]) * -1
    else:
        dew_point = int(temperature_split[1])
    temp_dictionary["temperature"] = temperature
    temp_dictionary["dew_point"] = dew_point
    return temp_dictionary

def get_wind(wind_token, variable_wind_token=None):
    start_vrb_wind = None
    end_vrb_wind = None
    if variable_wind_token != None:
        variable_wind_split = variable_wind_token.split("V")
        start_vrb_wind = int(variable_wind_split[0])
        end_vrb_wind = int(variable_wind_split[1])
    if wind_token.endswith("KT"):
        wind_token_fixed = wind_token.removesuffix("KT")
    if wind_token.endswith("MPS"):
        wind_token_fixed = wind_token.removesuffix("MPS")
    if "VRB" in wind_token_fixed:
        wind_direction = None
    else:
        wind_direction = int(wind_token_fixed[0:3])
    if "G" in wind_token_fixed:
        wind_token_gust = wind_token_fixed.split("G")
        wind_speed = int(wind_token_gust[0][3:])
        wind_gust = int(wind_token_gust[1][0:])
    else:
        wind_gust = None
        wind_speed = int(wind_token_fixed[3:])
    if wind_token.endswith("MPS"):
        wind_speed = wind_speed * 1.944
        if wind_gust != None:
            wind_gust *= 1.944
    wind_dictionary = {"direction": wind_direction, 
                       "speed": wind_speed, 
                       "gust": wind_gust, 
                       "variable_wind_start": start_vrb_wind, 
                       "variable_wind_end":end_vrb_wind}
    return wind_dictionary

def get_weather(sky_wxr_token):
    weather_condition_list = []
    sky_condition_list = []
    for token in sky_wxr_token:
        if token.startswith(("FEW", "SCT", "BKN", "OVC", "VV","CLR","NSC")):
            sky_condition_list.append(token)
        else:
            weather_condition_list.append(token)
    wxr_and_sky_dictionary = {"weather": weather_condition_list, "sky": sky_condition_list}
    return wxr_and_sky_dictionary 


def get_visibility(visibility_token):
    if visibility_token == "CAVOK":
        visibility_dictionary = {"visibility": "CAVOK"}
    else:
        visibility_dictionary = {"visibility": visibility_token}
    return visibility_dictionary


def parse_metar(raw_metar):
    # Declaring Variables
    visibility_token = None
    station = None
    time = None
    wind_token = None
    variable_wind_token = None
    sky_wxr_token = []
    temp_token = None
    rvr_token = None
    altimeter = None
    cloud_prefixes = ("FEW","SCT","BKN","OVC","VV","CLR","NSC")

    clean_up = raw_metar.strip().split()
    # For Loop Parsing by Category
    for token in clean_up:
        if token.endswith("SM"):
            visibility_token = token
        elif len(token) == 4:
            if  token == "AUTO":
                continue
            elif token.isdigit():
                visibility_token = token
            elif station != None:
                sky_wxr_token.append(token)
            else:
                station = token
        elif token.endswith("Z") and len(token) == 7:
            time = token
        elif token.endswith("KT") or token.endswith("MPS"):
            wind_token = token
        elif len(token) == 7 and token[3] == "V" and token[0:3].isdigit() and token[4:7].isdigit():
            variable_wind_token = token
        elif token.startswith(cloud_prefixes):
            sky_wxr_token.append(token)
        elif token.startswith("R") and "/" in token:
            rvr_token = token
        elif "/" in token:
            temp_token = token
        elif token.startswith("Q") or token.startswith("A"):
            altimeter = token
        elif token == "RMK" or token == "TEMPO" or token == "BECMG" or token == "NOSIG":
            break
        else:
            if token == "METAR" or token == "COR" :
                continue
            elif token == "CAVOK":
                visibility_token = token
            elif station != None:
                sky_wxr_token.append(token)



    # Call Ups
    wind = get_wind(wind_token, variable_wind_token)
    visibility = get_visibility(visibility_token)
    sky_weather = get_weather(sky_wxr_token)
    temperature = get_temp(temp_token)

    metar_dictionary = {"origin": station, 
                        "time": time, 
                        "wind_speed": wind["speed"], 
                        "wind_direction": wind["direction"], 
                        "wind_gust": wind["gust"],
                        "variable_wind_start": wind["variable_wind_start"],
                        "variable_wind_end": wind["variable_wind_end"],
                        "visibility": visibility["visibility"],
                        "weather": sky_weather["weather"],
                        "clouds": sky_weather["sky"],
                        "temperature_C": temperature["temperature"],
                        "dew_point": temperature["dew_point"],
                        "altimeter": altimeter}
    return metar_dictionary

cleaned_report = []

with open("real_metars.txt") as file:
    for raw_metar in file:
        try:
            cleaned_report.append(parse_metar(raw_metar))
        except (ValueError, IndexError, TypeError, AttributeError):
            print(f"Mistake on METAR report: {raw_metar.strip()}")
        
#Full Report
for report in cleaned_report:
    print(report)
    print("")

#PANDAS
df = pd.DataFrame(cleaned_report)

#Wind Speeds
print("\n --STATIONS ABOVE 10KTS--")
if df.empty:
    print("NO DATA AVAILABLE!")
else:
    wnd_speed_10 = df[df["wind_speed"] > 10]
    print(wnd_speed_10[["origin", "wind_speed"]])

# Avg Temperature
print("\n --AVERAGE TEMPERATURE--")
if df.empty:
    print("NO DATA AVAILABLE!")
else:
    avg_temperature = df["temperature_C"].mean()
    print(f"{avg_temperature:.2f} degrees Celsius")

print("\n--PROGRAM COMPLETE--")