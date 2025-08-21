nav_by_age = {
    'sql': """
            SELECT age_group, SUM(nav) AS total_nav
            FROM (
              SELECT nav,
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
            ) sub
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
        """,
    'chart_path': 'nav_by_age.png',
    'x_col': 'age_group',
    'y_col': 'total_nav',
    'xlabel': 'Nhóm Tuổi',
    'ylabel': 'Tổng NAV',
    'title': 'Tương quan giữa NAV Người Dùng theo Nhóm Tuổi',
    'color': 'skyblue',
    'figsize': (8, 5),
}
top_10_nav = {
    'sql': """
            SELECT fullname, SUM(nav) AS total_nav
            FROM cust_info
            GROUP BY fullname
            ORDER BY total_nav DESC
            LIMIT 10;
        """,
    'chart_path': 'top_10_nav.png',
    'x_col': 'fullname',
    'y_col': 'total_nav',
    'xlabel': 'Người dùng (fullname)',
    'ylabel': 'Tổng NAV',
    'title': 'Top 10 Người Dùng Có NAV Cao Nhất',
    'color': 'skyblue',
    'figsize': (10, 6),
    'rotation': 45,
}
top_10_nav_decrease = {
    'sql': """
            SELECT fullname, pct_nav_change
            FROM cust_info
            WHERE pct_nav_change < 0
            ORDER BY pct_nav_change ASC
            LIMIT 10;
        """,
    'chart_path': 'top_10_nav_decrease.png',
    'x_col': 'fullname',
    'y_col': 'pct_nav_change',
    'xlabel': 'Người dùng (fullname)',
    'ylabel': 'Phần trăm giảm NAV (%)',
    'title': 'Top 10 Người Dùng Sụt Giảm NAV Mạnh Nhất (%)',
    'color': 'salmon',
    'figsize': (10, 6),
    'rotation': 45,
}
top_10_nav_increase = {
    'sql': """
            SELECT fullname, pct_nav_change
            FROM cust_info
            WHERE pct_nav_change > 0
            ORDER BY pct_nav_change DESC
            LIMIT 10;
        """,
    'chart_path': 'top_10_nav_increase.png',
    'x_col': 'fullname',
    'y_col': 'pct_nav_change',
    'xlabel': 'Người dùng (fullname)',
    'ylabel': 'Phần trăm tăng NAV (%)',
    'title': 'Top 10 Người Dùng Tăng Trưởng NAV Cao Nhất (%)',
    'color': 'lightgreen',
    'figsize': (10, 6),
    'rotation': 45,
}
