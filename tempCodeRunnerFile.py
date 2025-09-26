import dash
from dash import html, dcc, Input, Output, State
import pandas as pd
from dash_iconify import DashIconify
import plotly.graph_objs as go


# Load your data summary once (same as before)
def load_and_process_data():
    df = pd.read_csv('synthetic_ev_telemetry_dataset_multiuser_v2.csv')  # <-- update filename here
    df['soc_used'] = 100 - df['soc_percent']
    # Group by user_id and mode
    summary = df.groupby(['user_id', 'mode']).agg(
        hours_used=('timestamp_ms', lambda x: (x.max() - x.min()) / (1000 * 60 * 60)),
        avg_soc_used=('soc_used', 'mean'),
        distance_covered=('distance_km', 'sum')
    ).reset_index()
    return df, summary


df, summary_data = load_and_process_data()


app = dash.Dash(__name__, suppress_callback_exceptions=True)


# Theme colors
theme_colors = {
    'background': '#f8f9fa',
    'card_bg': '#ffffff',
    'text_primary': '#212529',
    'text_secondary': '#6c757d',
    'border': '#dee2e6',
    'button_bg': '#007bff',
    'button_text': '#ffffff',
    'navbar_bg': '#343a40',
    'navbar_text': '#ffffff',
    'navbar_gradient_start': '#2C3E50',
    'navbar_gradient_end': '#3498DB',
    'navbar_item_hover': 'rgba(255, 255, 255, 0.1)',
    'navbar_active': '#2ecc71',
    'navbar_border': '#34495e',
    'sport_mode': '#ff4757',
    'normal_mode': '#2ed573',
    'economy_mode': '#1e90ff',
    'card_dark': '#2f3542',
    'battery_good': '#2ed573',
    'battery_medium': '#ffa502',
    'battery_low': '#ff4757'
}


def mode_card(mode_name, hours, soc, distance):
    mode_properties = {
        'Sports': {
            'color': theme_colors['sport_mode'],
            'power': '150 kW',
            'temp': '45°C',
            'range': f'{distance:.1f}'
        },
        'Normal': {
            'color': theme_colors['normal_mode'],
            'power': '100 kW', 
            'temp': '36°C',
            'range': f'{distance:.1f}'
        },
        'Economy': {
            'color': theme_colors['economy_mode'],
            'power': '73 kW',
            'temp': '32°C',
            'range': f'{distance:.1f}'
        }
    }
    
    mode_info = mode_properties[mode_name]
    
    return html.Div([
        html.Div([
            html.H3(f"{mode_name} Mode", style={
                'color': mode_info['color'],
                'margin': '0',
                'fontSize': '1.8rem',
                'fontWeight': '600'
            })
        ], style={'marginBottom': '20px'}),
        
        html.Div([
            html.Div([
                html.H4("Distance Covered", style={
                    'color': '#fff',
                    'margin': '0 0 10px 0',
                    'fontSize': '1rem'
                }),
                html.Div([
                    DashIconify(
                        icon="material-symbols:ev-station",
                        color=mode_info['color'],
                        width=24,
                        style={'marginRight': '8px'}
                    ),
                    html.Span(f"{mode_info['range']} km", style={
                        'color': '#fff',
                        'fontSize': '1.2rem'
                    })
                ], style={'display': 'flex', 'alignItems': 'center'})
            ], style={'marginBottom': '20px'}),
            
            html.Div([
                html.H4("Battery Health", style={
                    'color': '#fff',
                    'margin': '0 0 10px 0',
                    'fontSize': '1rem'
                }),
                html.Div([
                    html.Div(style={
                        'width': f'{100-soc}%',
                        'height': '8px',
                        'backgroundColor': theme_colors['battery_good'],
                        'borderRadius': '4px',
                    })
                ], style={
                    'width': '100%',
                    'height': '8px',
                    'backgroundColor': 'rgba(255,255,255,0.1)',
                    'borderRadius': '4px',
                    'marginTop': '5px'
                }),
                html.Div(f"{100-soc:.1f}%", style={
                    'color': '#fff',
                    'marginTop': '5px',
                    'fontSize': '1.2rem'
                })
            ])
        ], style={'flex': '1'}),
        
        html.Div([
            html.Div([
                html.H4("Battery Temperature", style={
                    'color': '#fff',
                    'margin': '0 0 10px 0',
                    'fontSize': '1rem'
                }),
                html.Div([
                    DashIconify(
                        icon="mdi:temperature",
                        color=mode_info['color'],
                        width=24,
                        style={'marginRight': '8px'}
                    ),
                    html.Span(mode_info['temp'], style={
                        'color': '#fff',
                        'fontSize': '1.2rem'
                    })
                ], style={'display': 'flex', 'alignItems': 'center'})
            ], style={'marginBottom': '20px'}),
            
            html.Div([
                html.H4("Power Consumption", style={
                    'color': '#fff',
                    'margin': '0 0 10px 0',
                    'fontSize': '1rem'
                }),
                html.Div([
                    DashIconify(
                        icon="mdi:lightning-bolt",
                        color=mode_info['color'],
                        width=24,
                        style={'marginRight': '8px'}
                    ),
                    html.Span(mode_info['power'], style={
                        'color': '#fff',
                        'fontSize': '1.2rem'
                    })
                ], style={'display': 'flex', 'alignItems': 'center'})
            ])
        ], style={'flex': '1'})
    ], style={
        'background-color': theme_colors['card_dark'],
        'borderRadius': '12px',
        'padding': '25px',
        'width': '500px',
        'margin': '15px',
        'boxShadow': '0 4px 6px rgba(0,0,0,0.1)',
        'border': f'1px solid {mode_info["color"]}'
    })


def render_visualization_page():
    return html.Div([
        html.Div([
            html.Label('Select User:', style={'marginRight': '10px'}),
            dcc.Dropdown(
                id='user-dropdown',
                options=[{'label': f'User {i}', 'value': i} for i in range(1, 21)],
                value=1,
                style={'width': '200px'}
            )
        ], style={'marginBottom': '20px'}),
        
        html.Div([
            dcc.Graph(
                id='mode-distribution',
                style={'width': '50%', 'display': 'inline-block'}
            ),
            dcc.Graph(
                id='soc-usage',
                style={'width': '50%', 'display': 'inline-block'}
            ),
        ]),
        
        html.Div([
            dcc.Graph(
                id='distance-timeline',
                style={'width': '50%', 'display': 'inline-block'}
            ),
            dcc.Graph(
                id='mode-heatmap',
                style={'width': '50%', 'display': 'inline-block'}
            ),
        ])
    ])


app.layout = html.Div([
    # Navigation Bar
    html.Nav(style={
        'background': f'linear-gradient(135deg, {theme_colors["navbar_gradient_start"]}, {theme_colors["navbar_gradient_end"]})',
        'padding': '0.8rem 1.5rem',
        'position': 'fixed',
        'width': '100%',
        'top': 0,
        'left': 0,
        'right': 0,
        'zIndex': 1000,
        'display': 'flex',
        'alignItems': 'center',
        'justifyContent': 'space-between',
        'boxShadow': '0 2px 10px rgba(0,0,0,0.2)',
        'borderBottom': f'1px solid {theme_colors["navbar_border"]}',
        'boxSizing': 'border-box'
    }, children=[
        html.Div(style={
            'display': 'flex',
            'alignItems': 'center',
            'flex': '0 0 auto'
        }, children=[
            html.Button([
                DashIconify(icon="clarity:menu-line", width=24)
            ], id='btn_sidebar', style={
                'background': 'transparent',
                'border': 'none',
                'color': theme_colors['navbar_text'],
                'cursor': 'pointer',
                'marginRight': '20px',
                'padding': '8px',
                'borderRadius': '4px',
                'transition': 'background-color 0.3s'
            }),
            html.Div(style={'display': 'flex', 'alignItems': 'center'}, children=[
                DashIconify(
                    icon="mdi:car-electric", 
                    width=32,
                    style={'marginRight': '10px', 'color': theme_colors['navbar_text']}
                ),
                html.H4('EV Profile Dashboard', style={
                    'color': theme_colors['navbar_text'],
                    'margin': 0,
                    'fontSize': '1.4rem',
                    'fontWeight': '500'
                })
            ])
        ]),
        html.Div(style={
            'flex': '0 1 400px',
            'margin': '0 20px',
            'minWidth': '200px'
        }, children=[
            html.Div(style={
                'position': 'relative',
                'display': 'flex',
                'alignItems': 'center'
            }, children=[
                DashIconify(
                    icon="fe:search",
                    style={'position': 'absolute', 'left': '10px', 'color': theme_colors['text_secondary']}
                ),
                dcc.Input(
                    placeholder="Search...",
                    style={
                        'width': '100%',
                        'padding': '8px 35px',
                        'borderRadius': '20px',
                        'border': 'none',
                        'backgroundColor': 'rgba(255, 255, 255, 0.1)',
                        'color': theme_colors['navbar_text'],
                        'fontSize': '0.9rem'
                    }
                )
            ])
        ]),
        html.Div(style={
            'display': 'flex',
            'alignItems': 'center',
            'flex': '0 0 auto',
            'gap': '10px'
        }, children=[
            html.Button([
                DashIconify(icon="mdi:bell-outline", width=24),
                html.Span("2", style={
                    'position': 'absolute',
                    'top': '-5px',
                    'right': '-5px',
                    'backgroundColor': '#e74c3c',
                    'color': 'white',
                    'borderRadius': '50%',
                    'padding': '2px 6px',
                    'fontSize': '0.7rem'
                })
            ], style={
                'background': 'transparent',
                'border': 'none',
                'color': theme_colors['navbar_text'],
                'cursor': 'pointer',
                'padding': '8px',
                'borderRadius': '4px',
                'position': 'relative',
                'transition': 'background-color 0.3s',
                'marginRight': '10px'
            }),
            html.A([
                DashIconify(icon="carbon:document", style={'marginRight': '5px'}),
                "Docs"
            ], href='#', style={
                'color': theme_colors['navbar_text'],
                'textDecoration': 'none',
                'display': 'flex',
                'alignItems': 'center',
                'padding': '8px',
                'borderRadius': '4px',
                'transition': 'background-color 0.3s'
            }),
            html.Div(style={
                'display': 'flex',
                'alignItems': 'center',
                'padding': '5px 8px',
                'borderRadius': '20px',
                'backgroundColor': 'rgba(255, 255, 255, 0.1)',
                'cursor': 'pointer',
                'transition': 'background-color 0.3s'
            }, children=[
                html.Img(
                    src="https://ui-avatars.com/api/?name=User&background=random",
                    style={
                        'width': '28px',
                        'height': '28px',
                        'borderRadius': '50%',
                        'marginRight': '8px'
                    }
                ),
                html.Span("User", style={
                    'color': theme_colors['navbar_text'],
                    'fontSize': '0.9rem'
                }),
                DashIconify(
                    icon="mingcute:down-fill",
                    style={'marginLeft': '4px', 'color': theme_colors['navbar_text']}
                )
            ])
        ])
    ]),

    # Sidebar
    html.Div([
        html.Div([
            html.Img(src="https://upload.wikimedia.org/wikipedia/commons/8/8f/FEV_Logo.jpg",
                     style={'height': '50px', 'margin': '20px auto', 'display': 'block'}),
            html.Hr(style={'margin': '20px 0', 'borderColor': theme_colors['border']}),
            html.Div([
                html.H6("USER PROFILE", style={
                    'color': theme_colors['text_secondary'],
                    'fontSize': '12px',
                    'marginBottom': '10px',
                    'paddingLeft': '15px'
                }),
                html.Div([
                    html.Div("USERNAME", style={
                        'color': theme_colors['text_primary'],
                        'fontWeight': '600',
                        'marginBottom': '4px'
                    }),
                    html.Div("USERNAME@FEV.com", style={
                        'color': theme_colors['text_secondary'],
                        'fontSize': '12px'
                    })
                ], style={'padding': '0 15px', 'marginBottom': '20px'})
            ]),
            html.Hr(style={'margin': '20px 0', 'borderColor': theme_colors['border']}),
            html.Div([
                html.H6("NAVIGATION", style={
                    'color': theme_colors['text_secondary'],
                    'fontSize': '12px',
                    'marginBottom': '10px',
                    'paddingLeft': '15px'
                }),
                html.Nav([
                    html.A("Modes Analysis", href="#", id='nav-modes', n_clicks=0, style={
                        'display': 'block',
                        'color': theme_colors['text_primary'],
                        'padding': '10px 15px',
                        'textDecoration': 'none',
                        'borderRadius': '4px',
                        'margin': '2px 8px',
                        'transition': 'background-color 0.3s',
                        'cursor': 'pointer'
                    }),
                    html.A("Visualizations", href="#", id='nav-viz', n_clicks=0, style={
                        'display': 'block',
                        'color': theme_colors['text_primary'],
                        'padding': '10px 15px',
                        'textDecoration': 'none',
                        'borderRadius': '4px',
                        'margin': '2px 8px',
                        'transition': 'background-color 0.3s',
                        'cursor': 'pointer'
                    })
                ])
            ])
        ])
    ], id='sidebar', style={
        'position': 'fixed',
        'width': '250px',
        'height': '100vh',
        'background-color': theme_colors['card_bg'],
        'boxShadow': '2px 0 5px rgba(0,0,0,0.1)',
        'paddingTop': '60px',
        'overflow': 'auto',
        'zIndex': 999,
        'left': 0,
        'transition': 'left 0.3s ease'
    }),

    # Main content placeholder
    html.Div(id='page-content', style={
        'marginLeft': '250px',
        'paddingTop': '80px',
        'transition': 'margin-left 0.3s ease',
        'minHeight': '100vh'
    })
])


@app.callback(
    Output('sidebar', 'style'),
    Output('page-content', 'style'),
    Input('btn_sidebar', 'n_clicks'),
    State('sidebar', 'style'),
    State('page-content', 'style')
)
def toggle_sidebar(n_clicks, sidebar_style, page_style):
    if n_clicks and n_clicks % 2 == 1:
        sidebar_style['left'] = '-250px'
        page_style['marginLeft'] = '0'
    else:
        sidebar_style['left'] = '0'
        page_style['marginLeft'] = '250px'
    return sidebar_style, page_style


@app.callback(
    Output('page-content', 'children'),
    Input('nav-modes', 'n_clicks'),
    Input('nav-viz', 'n_clicks')
)
def render_page_content(modes_clicks, viz_clicks):
    ctx = dash.callback_context

    # Default to show Modes Analysis
    if not ctx.triggered:
        page = 'modes'
    else:
        clicked_id = ctx.triggered[0]['prop_id'].split('.')[0]
        if clicked_id == 'nav-modes':
            page = 'modes'
        elif clicked_id == 'nav-viz':
            page = 'viz'
        else:
            page = 'modes'

    if page == 'modes':
        return html.Div([
            html.Div([
                html.Label('Select User:', style={'marginRight': '10px'}),
                dcc.Dropdown(
                    id='modes-user-dropdown',
                    options=[{'label': f'User {i}', 'value': i} for i in range(1, 21)],
                    value=1,
                    style={'width': '200px'}
                )
            ], style={'marginBottom': '20px'}),
            html.Div(id='modes-user-cards')
        ], style={
            'padding': '40px'
        })
    elif page == 'viz':
        return render_visualization_page()


@app.callback(
    Output('modes-user-cards', 'children'),
    Input('modes-user-dropdown', 'value')
)
def update_modes_user_cards(selected_user):
    _, summary = load_and_process_data()
    user_summary = summary[summary['user_id'] == selected_user]
    return html.Div([
        mode_card(row['mode'], row['hours_used'], row['avg_soc_used'], row['distance_covered'])
        for _, row in user_summary.iterrows()
    ], style={
        'display': 'flex',
        'justifyContent': 'center',
        'alignItems': 'center',
        'flexWrap': 'wrap',
        'gap': '30px'
    })


# Add callbacks for the visualizations
@app.callback(
    [Output('mode-distribution', 'figure'),
     Output('soc-usage', 'figure'),
     Output('distance-timeline', 'figure'),
     Output('mode-heatmap', 'figure')],
    [Input('user-dropdown', 'value')]
)
def update_visualizations(selected_user):
    df, summary = load_and_process_data()
    user_data = df[df['user_id'] == selected_user]
    user_summary = summary[summary['user_id'] == selected_user]
    
    # Mode Distribution Pie Chart
    mode_dist = {
        'data': [go.Pie(
            labels=user_summary['mode'],
            values=user_summary['hours_used'],
            hole=0.4
        )],
        'layout': {
            'title': 'Mode Usage Distribution',
            'showlegend': True
        }
    }
    
    # SOC Usage Bar Chart
    soc_usage = {
        'data': [go.Bar(
            x=user_summary['mode'],
            y=user_summary['avg_soc_used'],
            marker_color=['#ff4757', '#2ed573', '#1e90ff']
        )],
        'layout': {
            'title': 'Average Battery Usage by Mode',
            'xaxis': {'title': 'Mode'},
            'yaxis': {'title': 'Average SOC Used (%)'}
        }
    }
    
    # Distance Timeline
    timeline = {
        'data': [go.Scatter(
            x=user_data['timestamp_ms'],
            y=user_data['distance_km'],
            mode='lines+markers',
            name='Distance Covered'
        )],
        'layout': {
            'title': 'Distance Covered Over Time',
            'xaxis': {'title': 'Time'},
            'yaxis': {'title': 'Distance (km)'}
        }
    }
    
    # Mode Usage Heatmap
    mode_pivot = pd.pivot_table(
        user_data,
        values='soc_used',
        index=['mode'],
        columns=pd.cut(user_data['timestamp_ms'], bins=10),
        aggfunc='mean'
    )
    
    heatmap = {
        'data': [go.Heatmap(
            z=mode_pivot.values,
            x=mode_pivot.columns.astype(str),
            y=mode_pivot.index,
            colorscale='Viridis'
        )],
        'layout': {
            'title': 'Mode Usage Intensity Over Time',
            'xaxis': {'title': 'Time Period'},
            'yaxis': {'title': 'Mode'}
        }
    }
    
    return mode_dist, soc_usage, timeline, heatmap


if __name__ == '__main__':
    app.run(debug=True)
