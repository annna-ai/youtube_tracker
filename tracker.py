import sqlite3
import argparse


def started():
    print('tracker started')


def put_data():
    connection = sqlite3.connect('sessions.db')
    cursor = connection.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sessions(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    Date DATE,
    Duration_minutes INT,
    url VARCHAR

                )''')
    connection.commit()
    connection.close()


def insert_session(args):
    if not args.duration.isdigit():
        return 'Has to be a number'
    if not args.url:
        args.url = ''

    connection = sqlite3.connect('sessions.db')
    cursor = connection.cursor()
    cursor.execute('''
    insert into sessions(Date, Duration_minutes, url) VALUES(?,?,?)
    
    ''', (args.date, args.duration, args.url))

    connection.commit()
    connection.close()


def get_daily_goals():
    connection = sqlite3.connect('sessions.db')
    cursor = connection.cursor()
    cursor.execute('''
        SELECT SUM(Duration_minutes),Date FROM sessions GROUP BY Date         
                   ''')

    columns = cursor.fetchall()
    for column in columns:
        print(column)

    connection.commit()
    connection.close()


def get_weekly_total():

    connection = sqlite3.connect('sessions.db')
    cursor = connection.cursor()
    cursor.execute('''
        SELECT SUM(Duration_minutes),Date FROM sessions WHERE Date >= date('now', '-7 days')      
                   ''')
    column = cursor.fetchall()

    connection.commit()
    connection.close()
    return column


def get_all_sessions(args=None):

    connection = sqlite3.connect('sessions.db')
    cursor = connection.cursor()
    if args and args.today:
        cursor.execute('''
        SELECT SUM(Duration_minutes),Date FROM sessions WHERE Date = date('now')
                       ''')
        today = cursor.fetchall()
        connection.commit()
        connection.close()
        print(args.today)
        print(today)
        return today

    cursor.execute('''
    SELECT * FROM sessions
    ''')

    columns = cursor.fetchall()
    collection = []
    for column in columns:
        collection.append(column)

    connection.commit()
    connection.close()

    return collection


def show_both_summary(args=None):
    get_daily_goals()
    get_weekly_total()


def display_report(args=None):
    tables = ''
    data = get_all_sessions()
    week = get_weekly_total()
    for row in data:
        table = f'''
        <tr>
            <td>{row[0]}</td>
            <td>{row[1]}</td>
            <td>{row[2]}</td>
            <td>{row[3]}</td>
        </tr>
        
        '''
        tables = tables + table

    with open('sessions.html', 'w')as f:
        f.write(f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Your Sessions</title>
            </head>
        <body>
            <h1>Your Sessions</h1>
                <table border = '1x'>
                <tr>
                <th>ID</th>
                <th>Date</th>
                <th>Duration</th>
                <th>url</th>
                </tr>
                {tables}
                </table>
                <h1>Week Report</h1>
                <table border = '1x'>
                <tr>
                <th>Duration</th>
                <th>Week</th>
                </tr>
                <tr>
                <td>{week[0][0]}</td>
                <td>{week[0][1]}</td>
                </tr>
                </table>
        </body>
        </html>
        ''')


def clear_sessions(args=None):
    confirmation = input(
        'Are you sure you would like to clear all sessions? (y/n): ').lower().strip()
    if confirmation == 'y':
        connection = sqlite3.connect('sessions.db')
        cursor = connection.cursor()
        cursor.execute('''
        DELETE FROM sessions
                       ''')
        connection.commit()
        connection.close()
    else:
        return f'Not valid response'


parser = argparse.ArgumentParser()
subparsers = parser.add_subparsers()
log = subparsers.add_parser('log')
view = subparsers.add_parser('view')
summary = subparsers.add_parser('summary')
report = subparsers.add_parser('report')
clear = subparsers.add_parser('clear')
report.set_defaults(func=display_report)
summary.set_defaults(func=show_both_summary)
log.set_defaults(func=insert_session)
view.set_defaults(func=get_all_sessions)
clear.set_defaults(func=clear_sessions)
log.add_argument('--date')
log.add_argument('--duration')
log.add_argument('--url')
view.add_argument('--today', action='store_true')
args = parser.parse_args()
if hasattr(args, 'func'):
    args.func(args)


started()
put_data()

print(get_all_sessions())
display_report()
