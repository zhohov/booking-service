from datetime import date, timedelta

PASSWORD = 'TestPassword123!'


def stay(start=1, end=4):
    today = date.today()
    return {
        'check_in': str(today + timedelta(days=start)),
        'check_out': str(today + timedelta(days=end)),
    }
