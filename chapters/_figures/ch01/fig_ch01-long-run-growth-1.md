```{python}
import numpy as np

mpd = pd.read_excel(EXTERNAL / "maddison" / "mpd2023_web.xlsx", sheet_name="Full data")
life = pd.read_csv(EXTERNAL / "owid" / "life-expectancy.csv")

# OWID's country series are annual after 1950 and sparse before; fill gaps inside each
# country's own record by straight lines (never beyond its first or last observation).
life = life[life["code"].notna() & ~life["code"].str.startswith("OWID")]
filled = []
for code, g in life.groupby("code"):
    s = g.set_index("year")["life_expectancy_0"]
    s = s.reindex(range(s.index.min(), s.index.max() + 1)).interpolate(limit_area="inside")
    filled.append(pd.DataFrame({"countrycode": code, "year": s.index, "life": s.values}))
life = pd.concat(filled)
d = mpd.merge(life, on=["countrycode", "year"]).dropna(subset=["gdppc", "pop", "life"])

# The world as a whole: Maddison's world GDP per person and OWID's world life expectancy.
reg = pd.read_excel(EXTERNAL / "maddison" / "mpd2023_web.xlsx", sheet_name="Regional data", header=None)
world_gdp = reg.iloc[2:, [0, 9]].dropna().set_index(0)[9]
world_life = pd.read_csv(EXTERNAL / "owid" / "life-expectancy.csv").query("code == 'OWID_WRL'").set_index("year")["life_expectancy_0"]

years = [1820, 1850, 1870, 1890, 1900, 1913, 1918, 1920, 1929, 1938, 1945, 1950,
         1960, 1970, 1980, 1990, 2000, 2010, 2020, 2022]
regions = ["Western Europe", "Western Offshoots", "Eastern Europe", "Latin America",
           "East Asia", "South and South East Asia", "Middle East and North Africa", "Sub Saharan Africa"]
colors = dict(zip(regions, [TEAL, COPPER, INDIGO, GOLD, PLUM, GREEN, BLUE, RED]))
names = {"Western Offshoots": "U.S., Canada, Australia, NZ", "Sub Saharan Africa": "Sub-Saharan Africa",
         "South and South East Asia": "South & Southeast Asia", "Middle East and North Africa": "Middle East & N. Africa"}
size_ref = 2 * d["pop"].max() / 60 ** 2   # largest bubble about 60 px across

def traces(year):
    out = []
    for r in regions:
        g = d[(d["year"] == year) & (d["region"] == r)]
        out.append(go.Scatter(
            x=g["gdppc"], y=g["life"], mode="markers", name=names.get(r, r), legendgroup=r,
            marker=dict(size=g["pop"], sizemode="area", sizeref=size_ref, sizemin=3,
                        color=colors[r], opacity=0.8, line=dict(color="white", width=1)),
            customdata=np.stack([g["country"], g["pop"] / 1000], axis=-1),
            hovertemplate="<b>%{customdata[0]}</b><br>GDP per person: &#36;%{x:,.0f}"
                          "<br>Life expectancy: %{y:.0f} years<br>Population: %{customdata[1]:,.0f} million<extra></extra>"))
    wy = world_life.get(year, np.nan)
    out.append(go.Scatter(x=[world_gdp.get(year, np.nan)], y=[wy], mode="markers+text", name="World",
                          marker=dict(size=16, color="rgba(0,0,0,0)", line=dict(color=INK, width=2.5)),
                          text=["World"], textposition="middle right",
                          hovertemplate="<b>World</b><br>GDP per person: &#36;%{x:,.0f}<br>Life expectancy: %{y:.0f} years<extra></extra>"))
    return out

last = years[-1]
fig = go.Figure(data=traces(last),
                frames=[go.Frame(data=traces(y), name=str(y)) for y in years])
house_style(fig, 640)
fig.update_layout(
    hovermode="closest", margin=dict(t=100, b=10),
    legend=dict(orientation="h", y=1.01, yanchor="bottom", x=0, font_size=12),
    annotations=[dict(text=str(last), x=0.98, y=0.06, xref="paper", yref="paper", showarrow=False,
                      font=dict(size=56, color="#D8D1C1"), xanchor="right")],
    sliders=[dict(active=len(years) - 1, currentvalue=dict(prefix="Year: "), pad=dict(t=40),
                  steps=[dict(method="animate", label=str(y),
                              args=[[str(y)], dict(mode="immediate", frame=dict(duration=0, redraw=True),
                                                   transition=dict(duration=0))]) for y in years])],
    updatemenus=[dict(type="buttons", showactive=False, x=0, y=-0.05, xanchor="right", yanchor="top",
                      pad=dict(t=40, r=10),
                      buttons=[dict(label="&#9654; Play", method="animate",
                                    args=[[str(y) for y in years],
                                          dict(frame=dict(duration=600, redraw=True), fromcurrent=False,
                                               transition=dict(duration=0))])])])
for fr in fig.frames:   # keep the big year label in step with the slider
    fr.layout = dict(annotations=[dict(fig.layout.annotations[0].to_plotly_json(), text=fr.name)])
fig.update_xaxes(type="log", range=[np.log10(300), np.log10(150_000)], title="GDP per person (2011 dollars, log scale)",
                 tickvals=[500, 1000, 2000, 5000, 10000, 20000, 50000, 100000], tickprefix="$", tickformat=",")
fig.update_yaxes(range=[15, 90], title="Life expectancy at birth (years)")
fig.show()
```

::: {.fig-caption}
**Figure @@N@@. Since 1820, income and life expectancy have risen almost everywhere.** [Long-run growth and human well-being, by region]{.fig-sub} Since 1820, income per person and life expectancy
have risen across nearly the entire world, interrupted by wars and pandemics. Each bubble is a country,
sized by population; the open circle is the world as a whole. Drag the slider or press Play. Before 1900
only a few countries have both series, so early years show few bubbles. Sources: Maddison Project Database,
version 2023 (Bolt and van Zanden 2024, *Journal of Economic Surveys*); Our World in Data, life expectancy at
birth (Riley; Zijdeman et al.; HMD; UN WPP), with gaps between observed years filled by straight lines.
:::
