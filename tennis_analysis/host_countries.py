"""Explicit host-country enrichment for 2010-2024; not supplied by match CSVs.

Most labels are venue cities. Moving Finals use edition-specific rules.
Unrecognized labels return None and must remain excluded from home analysis.
Codes follow the sporting IOC convention used in the source player fields.
"""
COUNTRY_CITIES = {
 'ARG': 'Buenos Aires|Cordoba|Buenos Aires 125',
 'AUS': 'Australian Open|Adelaide|Adelaide 1|Adelaide 2|Brisbane|Sydney|Hobart|Melbourne|Melbourne 1|Melbourne 2|Great Ocean Road Open|Murray River Open|Yarra Valley Classic|Gippsland Trophy|Grampians Trophy|Phillip Island Trophy',
 'AUT': 'Vienna|Kitzbuhel|Linz|Bad Gastein',
 'AZE': 'Baku',
 'BEL': 'Antwerp|Brussels',
 'BIH': 'Banja Luka',
 'BRA': 'Sao Paulo|Rio de Janeiro|Rio De Janeiro|ATP Rio de Janeiro|Costa Do Sauipe|Florianopolis',
 'BUL': 'Sofia',
 'CAN': 'Canada Masters|Toronto|Montreal|Quebec City|Granby',
 'CHI': 'Santiago|Vina del Mar',
 'CHN': 'Beijing|Shanghai Masters|Chengdu|Shenzhen|Zhuhai|Hangzhou|Guangzhou|Wuhan|Tianjin|Nanchang|Zhengzhou|Ningbo|Jiujiang|Shenzhen Finals',
 'COL': 'Bogota',
 'CRO': 'Umag|Zagreb|Bol',
 'CZE': 'Prague|Ostrava',
 'DEN': 'Copenhagen',
 'ECU': 'Quito',
 'ESP': 'Barcelona|Madrid Masters|Madrid|Valencia|Mallorca|Marbella|Gijon|Tenerife|Calvia',
 'EST': 'Tallinn',
 'FRA': 'Roland Garros|Paris Masters|Paris|Marseille|Montpellier|Metz|Lyon|Nice|Strasbourg|Limoges|Rouen',
 'GBR': "Wimbledon|Queen's Club|Eastbourne|Nottingham|London Olympics|Birmingham",
 'GER': 'Hamburg|Munich|Stuttgart|Halle|Dusseldorf|Cologne 1|Cologne 2|Berlin|Bad Homburg|Nuremberg|Nurnberg',
 'HKG': 'Hong Kong',
 'HUN': 'Budapest',
 'IND': 'Chennai|Pune',
 'ISR': 'Tel Aviv',
 'ITA': 'Rome Masters|Rome|Cagliari|Sardinia|Parma|Naples|Florence|Palermo|Courmayeur',
 'JPN': 'Tokyo|Osaka|Hiroshima|Japan Open Tokyo|Tokyo Olympics',
 'KAZ': 'Astana|Nur-Sultan|Almaty',
 'KOR': 'Seoul',
 'LAT': 'Jurmala',
 'LUX': 'Luxembourg',
 'MAR': 'Casablanca|Marrakech|Fes|Rabat',
 'MAS': 'Kuala Lumpur',
 'MEX': 'Acapulco|Los Cabos|Monterrey|Guadalajara|Guadalajara 2|Merida|Cancun Finals|Guadalajara Finals',
 'MON': 'Monte Carlo Masters',
 'NED': "Rotterdam|s Hertogenbosch|'s Hertogenbosch|s-Hertogenbosch|S-Hertogenbosch",
 'NZL': 'Auckland',
 'POL': 'Warsaw|Katowice|Gdynia',
 'POR': 'Estoril|Oeiras',
 'QAT': 'Doha',
 'ROU': 'Bucharest|Cluj Napoca|Cluj-Napoca|Cluj-Napoca 1|Cluj-Napoca 2|Iasi',
 'RSA': 'Johannesburg',
 'RUS': 'Moscow|St. Petersburg|St Petersburg',
 'SIN': 'Singapore',
 'SLO': 'Portoroz',
 'SRB': 'Belgrade|Belgrade 2',
 'SUI': 'Basel|Gstaad|Geneva|Lausanne|Lugano|Biel',
 'SWE': 'Bastad|Stockholm',
 'THA': 'Bangkok|Pattaya|Hua Hin|Hua Hin 2',
 'TPE': 'Taipei|Kaohsiung',
 'TUN': 'Monastir',
 'TUR': 'Antalya|Istanbul',
 'UAE': 'Dubai|Abu Dhabi',
 'USA': 'US Open|Us Open|Indian Wells Masters|Indian Wells|Miami Masters|Miami|Cincinnati Masters|Cincinnati|Washington|Winston-Salem|Delray Beach|Newport|Atlanta|Houston|Memphis|San Jose|Los Angeles|New York|New Haven|Dallas|San Diego|Charleston|Charleston 1|Charleston 2|Stanford|Cleveland|Austin|Chicago 1|Chicago 2|Lexington|Carlsbad|Ponte Vedra Beach|Fort Worth Finals',
 'UZB': 'Tashkent',
 'KSA': 'Riyadh Finals',
}
HOSTS = {city: ioc for ioc, cities in COUNTRY_CITIES.items() for city in cities.split('|')}
ATP_FINALS_SOURCE = 'https://www.nittoatpfinals.com/en/heritage/singles-champions'
WTA_FINALS_SOURCE = 'https://www.wtatennis.com/news/1438221/from-singapore-to-shenzhen-wta-finals-handover-takes-place'

def host_country(name, year, tour):
    name = str(name).strip()
    year = int(year)
    if name == 'Tour Finals' and tour == 'atp':
        return ('GBR' if year <= 2020 else 'ITA', 'Edition-specific London/Turin rule', ATP_FINALS_SOURCE)
    if name in ['WTA Championships', 'WTA Finals'] and tour == 'wta':
        mapping = {2010:'QAT',2011:'TUR',2012:'TUR',2013:'TUR',2014:'SIN',2015:'SIN',2016:'SIN',2017:'SIN',2018:'SIN',2019:'CHN',2021:'MEX',2022:'USA',2023:'MEX',2024:'KSA'}
        return (mapping.get(year), 'Edition-specific WTA Finals host', WTA_FINALS_SOURCE)
    # The second-tier season-ending event moved from Bali to Sofia in 2012.
    if name == 'Tournament of Champions':
        return ('INA' if year <= 2011 else 'BUL', 'Edition-specific Bali/Sofia rule',
                f'https://www.wtatennis.com/tournaments/1043/sofia/{year}')
    return (HOSTS.get(name), 'Manual venue/country lookup' if name in HOSTS else 'Unmapped: excluded', '')
