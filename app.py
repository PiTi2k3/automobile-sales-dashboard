import pandas as pd
import plotly.express as px
from dash import Dash, dcc, html, Input, Output

# ============================
# Đọc dữ liệu
# ============================
data = pd.read_csv("dulieubanxe.csv")

# ============================
# Khởi tạo Dash app
# ============================
app = Dash(__name__)
app.title = "Automobile Sales Dashboard"

# ============================
# Layout
# ============================
app.layout = html.Div([
    # Title
    html.H1(
        "Automobile Sales Statistics Dashboard",
        style={'textAlign': 'center', 'color': '#503D36', 'font-size': 24}
    ),

    # Dropdown chọn loại báo cáo
    html.Label("Select Report Type"),
    dcc.Dropdown(
        id='dropdown-statistics',
        options=[
            {'label': 'Yearly Statistics', 'value': 'Yearly Statistics'},
            {'label': 'Recession Period Statistics', 'value': 'Recession Period Statistics'}
        ],
        placeholder="Select Statistics",
        style={'width': '60%', 'padding': '3px', 'font-size': '20px', 'text-align-last': 'center'}
    ),

    # Dropdown chọn năm
    html.Label("Select Year"),
    dcc.Dropdown(
        id='select-year',
        options=[{'label': i, 'value': i} for i in sorted(data['Year'].unique())],
        placeholder="Select Year"
    ),

    # Output container hiển thị chart
    html.Div(id='output-container', className='chart-grid', style={'display': 'flex', 'flex-wrap': 'wrap'})
])

# ============================
# Callback để enable/disable Year Dropdown
# ============================
@app.callback(
    Output('select-year', 'disabled'),
    Input('dropdown-statistics', 'value')
)
def update_input_container(statistics):
    if statistics == 'Yearly Statistics':
        return False
    return True

# ============================
# Callback hiển thị các biểu đồ
# ============================
@app.callback(
    Output('output-container', 'children'),
    [Input('dropdown-statistics', 'value'),
     Input('select-year', 'value')]
)
def update_output_container(selected_statistics, input_year):

 if selected_statistics == "Recession Period Statistics":
        recession_data = data[data['Recession'] == 1]

        # Plot 1: Automobile sales fluctuation over recession years (line), doanh do tb qua cac nam
        yearly_rec = recession_data.groupby('Year')['Automobile_Sales'].mean().reset_index()
        R_chart1 = dcc.Graph(figure=px.line(yearly_rec, x='Year', y='Automobile_Sales',title="Automobile Sales during Recession"))

        # Plot 2: Average vehicles sold by Vehicle type (bar), doanh so trung binh theo loaij xe
        average_sales = recession_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
        R_chart2 = dcc.Graph(figure=px.bar(average_sales, x='Vehicle_Type', y='Automobile_Sales',title="Average Vehicle Sales by Vehicle Type"))

        # Plot 3: Pie chart for total expenditure share by vehicle type during recessions, ty le chi phi quang cao theo loaij xe
        exp_rec = recession_data.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()

        R_chart3 = dcc.Graph(figure=px.pie(exp_rec,values='Advertising_Expenditure',names='Vehicle_Type', title="Ad Expenditure Share by Vehicle Type during Recession"))

# -------------------------------------------------------------------

# Plot 4: Effect of unemployment rate on vehicle type and sales (Bar chart) tac dong len ty e=le that nghiep
        unemp_data = recession_data.groupby(['unemployment_rate', 'Vehicle_Type'])['Automobile_Sales'].mean().reset_index()
        R_chart4 = dcc.Graph( figure=px.bar(unemp_data,
                  x='unemployment_rate',
                  y='Automobile_Sales',
                  color='Vehicle_Type',
                  labels={'unemployment_rate': 'Unemployment Rate',
                          'Automobile_Sales': 'Average Automobile Sales'},
                  title='Effect of Unemployment Rate on Vehicle Type and Sales'))

# -------------------------------------------------------------------

# Return layout with charts
        return [
            html.Div(className='chart-item',
                     children=[html.Div(children=R_chart1),
                       html.Div(children=R_chart2)],
             style={'display': 'flex'}),
            html.Div(className='chart-item',
                      children=[html.Div(children=R_chart3),
                       html.Div(children=R_chart4)],
                       style={'display': 'flex'})
]

 elif (input_year and selected_statistics == "Yearly Statistics"):
    yearly_data = data[data['Year'] == input_year]

               # Plot 1 : Yearly Automobile sales using line chart for the whole period.
     # grouping data for plotting. Hint:Use the columns Year and Automobile_Sales.
    yas = data.groupby('Year')['Automobile_Sales'].mean().reset_index()
    Y_chart1 = dcc.Graph(figure=px.line(yas,x='Year',y='Automobile_Sales',title="Yearly Automobile Sales (All Years)"))
            
    # --------------------------------------------------------
    # Plot 2 : Total Monthly Automobile sales using line chart.
    # grouping data for plotting. Hint:Use the columns Month and Automobile_Sales.
    mas = yearly_data.groupby('Month')['Automobile_Sales'].sum().reset_index()
    mas = mas.sort_values('Month')   # sắp xếp cho đúng thứ tự tháng
    Y_chart2 = dcc.Graph(figure=px.line(mas,x='Month', y='Automobile_Sales', title='Total Monthly Automobile Sales'))
    # --------------------------------------------------------
    # Plot 3 : Bar chart for average number of vehicles sold during the given year
    # grouping data for plotting. Hint:Use the columns Vehicle_Type and Automobile_Sales
    avr_vdata = yearly_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
    Y_chart3 = dcc.Graph(figure=px.bar(avr_vdata, x='Vehicle_Type', y='Automobile_Sales',title='Average Vehicles Sold by Vehicle Type in the year {}'.format(input_year)))
    # --------------------------------------------------------
    # Plot 4 : Total Advertisement Expenditure for each vehicle using pie chart
    # grouping data for plotting. Hint:Use the columns Vehicle_Type and Advertising_Expenditure
    exp_data = yearly_data.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
    Y_chart4 = dcc.Graph(figure=px.pie(exp_data, values='Advertising_Expenditure',names='Vehicle_Type',title='Total Advertisement Expenditure for Each Vehicle'))
    # --------------------------------------------------------
    # Return layout with charts
    return [
        html.Div(className='chart-item',
                 children=[html.Div(children=Y_chart1),
                           html.Div(children=Y_chart2)],
                 style={'display': 'flex'}),
        html.Div(className='chart-item',
                 children=[html.Div(children=Y_chart3),
                           html.Div(children=Y_chart4)],
                 style={'display': 'flex'})
    ]




# ============================
# Run server
# ============================
if __name__ == '__main__':
    app.run_server(debug=True)
