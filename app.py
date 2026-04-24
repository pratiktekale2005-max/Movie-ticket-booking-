satop from flask import Flask, render_template, request, redirect
import mysql.connector

app = Flask(__name__)

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="movie_db"
)

cursor = db.cursor()

# ---------------- HOME ----------------
@app.route('/')
def index():
    cursor.execute("SELECT * FROM Movies")
    movies = cursor.fetchall()
    return render_template('index.html', movies=movies)


# ---------------- BOOK PAGE ----------------
@app.route('/book/<int:movie_id>')
def book(movie_id):
    cursor.execute("SELECT * FROM Shows WHERE movie_id=%s", (movie_id,))
    shows = cursor.fetchall()

    cursor.execute("SELECT * FROM Seats WHERE is_booked=0")
    seats = cursor.fetchall()

    return render_template('book.html', shows=shows, seats=seats)


# ---------------- CONFIRM BOOKING ----------------
@app.route('/confirm', methods=['POST'])
def confirm():
    name = request.form['name']
    show_id = request.form['show_id']
    seat_id = request.form['seat_id']   # ✅ IMPORTANT

    # insert booking WITH seat_id
    cursor.execute(
        "INSERT INTO Bookings (user_name, show_id, seat_id, booking_date) VALUES (%s,%s,%s,NOW())",
        (name, show_id, seat_id)
    )

    # mark seat as booked
    cursor.execute(
        "UPDATE Seats SET is_booked=1 WHERE seat_id=%s",
        (seat_id,)
    )

    db.commit()

    return render_template('success.html')

# ---------------- VIEW BOOKINGS ----------------
@app.route('/bookings')
def bookings():
    cursor.execute("""
        SELECT booking_id, user_name, show_id, seat_id
        FROM Bookings
    """)
    data = cursor.fetchall()

    return render_template('bookings.html', bookings=data)

# ---------------- FEEDBACK ----------------
@app.route('/feedback', methods=['GET','POST'])
def feedback():
    if request.method == 'POST':
        name = request.form['name']
        movie_id = request.form['movie_id']
        rating = request.form['rating']
        comment = request.form['comment']

        cursor.execute(
            "INSERT INTO Feedback (user_name, movie_id, rating, comments) VALUES (%s,%s,%s,%s)",
            (name, movie_id, rating, comment)
        )

        db.commit()
        return redirect('/')

    return render_template('feedback.html')






@app.route('/cancel/<int:booking_id>/<int:seat_id>')
def cancel(booking_id, seat_id):

    print("CANCEL HIT:", booking_id, seat_id)

    cursor.execute("DELETE FROM Bookings WHERE booking_id=%s", (booking_id,))
    cursor.execute("UPDATE Seats SET is_booked=0 WHERE seat_id=%s", (seat_id,))

    db.commit()

    return redirect('/bookings')

@app.route('/update/<int:booking_id>', methods=['GET', 'POST'])
def update(booking_id):

    if request.method == 'POST':
        new_seat = request.form['seat_id']

        # get old seat safely
        cursor.execute("SELECT seat_id FROM Bookings WHERE booking_id=%s", (booking_id,))
        result = cursor.fetchone()

        if result is None:
            return "Booking not found ❌"

        old_seat = result[0]

        # update booking
        cursor.execute(
            "UPDATE Bookings SET seat_id=%s WHERE booking_id=%s",
            (new_seat, booking_id)
        )

        # update seats
        cursor.execute("UPDATE Seats SET is_booked=0 WHERE seat_id=%s", (old_seat,))
        cursor.execute("UPDATE Seats SET is_booked=1 WHERE seat_id=%s", (new_seat,))

        db.commit()

        return redirect('/bookings')

    cursor.execute("SELECT * FROM Seats WHERE is_booked=0")
    seats = cursor.fetchall()

    return render_template('update.html', seats=seats, booking_id=booking_id)


# ---------------- RUN APP ----------------
if __name__ == '__main__':
    app.run(debug=True)