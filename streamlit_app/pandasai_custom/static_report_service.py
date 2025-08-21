import uuid
import matplotlib.pyplot as plt


def generate_nav_by_age_chart(chart_path):
    sql = """
    SELECT
      age_group,
      SUM(nav) AS total_nav
    FROM (
      SELECT
        nav,
        CASE
          WHEN date_part('year', age(current_date, date_of_birth)) < 25 THEN '<25'
          WHEN date_part('year', age(current_date, date_of_birth)) BETWEEN 25 AND 34 THEN '25-34'
          WHEN date_part('year', age(current_date, date_of_birth)) BETWEEN 35 AND 44 THEN '35-44'
          WHEN date_part('year', age(current_date, date_of_birth)) BETWEEN 45 AND 54 THEN '45-54'
          WHEN date_part('year', age(current_date, date_of_birth)) BETWEEN 55 AND 64 THEN '55-64'
          ELSE '65+'
        END AS age_group
      FROM cust_info
      WHERE nav IS NOT NULL
    ) AS sub
    GROUP BY age_group
    ORDER BY
      CASE age_group
        WHEN '<25' THEN 1
        WHEN '25-34' THEN 2
        WHEN '35-44' THEN 3
        WHEN '45-54' THEN 4
        WHEN '55-64' THEN 5
        ELSE 6
      END;
    """
    df_age_nav = execute_sql_query(sql)
    plt.figure(figsize=(8, 5))
    plt.bar(df_age_nav['age_group'], df_age_nav['total_nav'], color='skyblue')
    plt.xlabel('Nhóm Tuổi')
    plt.ylabel('Tổng NAV')
    plt.title('Tương quan giữa NAV Người Dùng theo Nhóm Tuổi')
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()


def generate_top_10_nav_chart(chart_path):
    sql = """
    SELECT
      fullname,
      SUM(nav) AS total_nav
    FROM cust_info
    GROUP BY fullname
    ORDER BY total_nav DESC
    LIMIT 10
    """
    df_top10 = execute_sql_query(sql)
    plt.figure(figsize=(10, 6))
    plt.bar(df_top10['fullname'], df_top10['total_nav'], color='skyblue')
    plt.xlabel('Người dùng (fullname)')
    plt.ylabel('Tổng NAV')
    plt.title('Top 10 Người Dùng Có NAV Cao Nhất')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()


def generate_top_10_nav_decrease_chart(chart_path):
    sql = """
    SELECT
        fullname,
        pct_nav_change
    FROM
        cust_info
    WHERE
        pct_nav_change < 0
    ORDER BY
        pct_nav_change ASC
    LIMIT 10;
    """
    df_top10_drop = execute_sql_query(sql)
    plt.figure(figsize=(10, 6))
    plt.bar(df_top10_drop['fullname'], df_top10_drop['pct_nav_change'], color='salmon')
    plt.xlabel('Người dùng (fullname)')
    plt.ylabel('Phần trăm giảm NAV (%)')
    plt.title('Top 10 Người Dùng Sụt Giảm NAV Mạnh Nhất (%)')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()


def generate_top_10_nav_increase_chart(chart_path):
    sql = """
    SELECT
        fullname,
        pct_nav_change
    FROM
        cust_info
    WHERE
        pct_nav_change > 0
    ORDER BY
        pct_nav_change DESC
    LIMIT 10;
    """
    df_top10_increase = execute_sql_query(sql)
    plt.figure(figsize=(10, 6))
    plt.bar(df_top10_increase['fullname'], df_top10_increase['pct_nav_change'], color='lightgreen')
    plt.xlabel('Người dùng (fullname)')
    plt.ylabel('Phần trăm tăng NAV (%)')
    plt.title('Top 10 Người Dùng Tăng Trưởng NAV Cao Nhất (%)')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(chart_path)
    plt.close()
