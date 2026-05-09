import os
import pandas as pd
from flask import Flask, render_template, request
import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt

app = Flask(__name__)

CSV_FILE = 'date/sales_data_sample.csv'


@app.route('/')
def index():

    # Проверка существования файла
    if not os.path.exists(CSV_FILE):
        return "CSV файл не найден!"

    # Загрузка данных
    df = pd.read_csv(CSV_FILE, encoding='latin1')

    # Удаление пропущенных значений
    df = df.fillna(0)

    # Создание столбца общей стоимости
    df['TOTAL_PRICE'] = df['QUANTITYORDERED'] * df['PRICEEACH']

    # Фильтрация по городу
    selected_city = request.args.get('city')

    if selected_city and selected_city != 'All':
        filtered_df = df[df['CITY'] == selected_city]
    else:
        filtered_df = df

    # Основная статистика
    total_orders = len(filtered_df)

    total_income = round(filtered_df['TOTAL_PRICE'].sum(), 2)

    best_product = (
        filtered_df.groupby('PRODUCTCODE')['QUANTITYORDERED']
        .sum()
        .idxmax()
    )

    best_category = (
        filtered_df.groupby('PRODUCTLINE')['TOTAL_PRICE']
        .sum()
        .idxmax()
    )

    best_city = (
        filtered_df['CITY']
        .value_counts()
        .idxmax()
    )

    # Таблица категорий
    category_table = (
        filtered_df.groupby('PRODUCTLINE')['TOTAL_PRICE']
        .sum()
        .reset_index()
    )

    # Список городов
    cities = sorted(df['CITY'].unique())

    # Построение графика
    plt.figure(figsize=(8, 5))

    plt.bar(
        category_table['PRODUCTLINE'],
        category_table['TOTAL_PRICE']
    )

    plt.xticks(rotation=45)
    plt.title('Sales by Category')
    plt.xlabel('Category')
    plt.ylabel('Total Sales')

    graph_path = 'static/sales_chart.png'

    plt.tight_layout()
    plt.savefig(graph_path)
    plt.close()

    return render_template(
        'index.html',
        total_orders=total_orders,
        total_income=total_income,
        best_product=best_product,
        best_category=best_category,
        best_city=best_city,
        tables=filtered_df.to_html(classes='data'),
        category_table=category_table.to_html(classes='data', index=False),
        cities=cities,
        selected_city=selected_city,
        graph='sales_chart.png'
    )


if __name__ == '__main__':
    app.run(debug=True)