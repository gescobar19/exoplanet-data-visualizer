import pandas as pd
import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px

# Load data (skip comment lines)
columns_needed = [
    'pl_name', 'pl_orbper', 'pl_rade', 'pl_bmasse',
    'discoverymethod', 'disc_year'
]
df = pd.read_csv('planetary_systems.csv', comment='#', usecols=columns_needed)
df = df.dropna()

app = dash.Dash(__name__)
app.title = "Exoplanet Data Visualizer"

app.layout = html.Div([
    html.H1("NASA Exoplanet Explorer", style={'textAlign': 'center'}),

    # Controls
    html.Div([
        html.Label("Discovery Method:"),
        dcc.Dropdown(
            id='method-dropdown',
            options=[{'label': m, 'value': m} for m in sorted(df['discoverymethod'].unique())],
            value=None, multi=True,
            placeholder="Select discovery method(s)"
        ),
        html.Br(),
        html.Label("Scatter X-axis scale:"),
        dcc.RadioItems(
            id='scale-radio',
            options=[{'label': 'Linear', 'value': 'linear'},
                     {'label': 'Log', 'value': 'log'}],
            value='linear',
            inline=True
        ),
    ], style={'width': '60%', 'margin': 'auto'}),

    # Graphs
    dcc.Graph(id='scatter-plot'),
    dcc.Graph(id='histogram'),
    dcc.Graph(id='trend-line'),

    # Data Table
    html.H3("Top 10 Largest Planets by Radius", style={'textAlign': 'center'}),
    dash_table.DataTable(
    id='top-planets-table',
    columns=[
        {"name": "Planet Name", "id": "pl_name"},
        {"name": "Radius (Earth radii)", "id": "pl_rade"},
        {"name": "Mass (Earth masses)", "id": "pl_bmasse"},
        {"name": "Discovery Method", "id": "discoverymethod"},
    ],
    style_table={'margin': 'auto', 'width': '70%'},
    style_cell={'textAlign': 'center'},
    page_size=10
)

])

@app.callback(
    [Output('scatter-plot', 'figure'),
     Output('histogram', 'figure'),
     Output('trend-line', 'figure'),
     Output('top-planets-table', 'data')],
    [Input('method-dropdown', 'value'),
     Input('scale-radio', 'value')]
)
def update_dashboard(selected_methods, x_scale):
    # Filter by discovery method
    filtered_df = df[df['discoverymethod'].isin(selected_methods)] if selected_methods else df.copy()

    # Scatter: Orbital period vs Radius
    scatter_fig = px.scatter(
        filtered_df,
        x='pl_orbper', y='pl_rade',
        color='discoverymethod',
        size='pl_bmasse',
        hover_data=['pl_name'],
        labels={
            'pl_orbper': 'Orbital Period (days)',
            'pl_rade': 'Planet Radius (Earth radii)',
            'pl_bmasse': 'Mass (Earth masses)',
            'discoverymethod': 'Discovery Method'
        },
        title="Exoplanet Orbital Period vs Radius"
    )
    scatter_fig.update_layout(xaxis_type=x_scale, transition_duration=500)

    # Histogram: Planet Mass
    hist_fig = px.histogram(
        filtered_df,
        x='pl_bmasse', nbins=30,
        color='discoverymethod',
        title="Planet Mass Distribution",
        labels={'pl_bmasse': 'Mass (Earth masses)', 
                'discoverymethod': 'Discovery Method'}
    )
    hist_fig.update_layout(transition_duration=500)

    # Trend Line: discoveries per year
    yearly = filtered_df.groupby('disc_year').size().reset_index(name='count')
    trend_fig = px.line(
        yearly,
        x='disc_year', y='count',
        markers=True,
        title="Number of Exoplanets Discovered per Year",
        labels={'disc_year': 'Discovery Year', 'count': 'Planets Discovered'}
    )

    # Top 10 largest planets table
    top_planets = (filtered_df.sort_values('pl_rade', ascending=False)
                   .head(10)[["pl_name", "pl_rade", "pl_bmasse", "discoverymethod"]]
                   .round(2))
    return scatter_fig, hist_fig, trend_fig, top_planets.to_dict('records')

if __name__ == '__main__':
    app.run(debug=True)
