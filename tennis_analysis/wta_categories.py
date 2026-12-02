"""Comparable broad WTA groups for chart 09, with historical top-tier rules."""
def category(row):
    name=str(getattr(row,'event',getattr(row,'tourney_name',''))).strip()
    year=int(row.season)
    if row.tourney_level=='G':
        return 'Grand Slams'
    if name in ['WTA Championships','WTA Finals','Singapore','Shenzhen Finals','Guadalajara Finals','Fort Worth Finals','Cancun Finals','Riyadh Finals']:
        return 'WTA Finals'
    top=name in ['Indian Wells','Miami','Madrid','Beijing','Rome','Montreal','Toronto','Cincinnati','Wuhan']
    top=top or (name=='Tokyo' and year<=2013 and row.tourney_level=='P')
    top=top or (name=='Dubai' and (year<=2011 or year>=2024 or (year>=2015 and year%2==1)))
    top=top or (name=='Doha' and (2012<=year<=2014 or year>=2024 or (year>=2015 and year%2==0)))
    top=top or (name in ['Guadalajara','Guadalajara 2'] and year in [2022,2023] and row.tourney_level=='P')
    return 'WTA 1000 / historical equivalents' if top else 'Other WTA events (mainly 250/500)'
