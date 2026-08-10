from flask import Blueprint, Response
from models import User, Trek, Booking
from decorators import role_required


export_bp = Blueprint(
    "export",
    __name__,
    url_prefix="/api/admin/export"
)



@export_bp.get("/users")
@role_required("admin")
def export_users():

    users = User.query.all()


    output = "Name,Email,Role\n"


    for user in users:

        output += f"{user.name},{user.email},{user.role}\n"



    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment;filename=users.csv"
        }
    )

@export_bp.get("/treks")
@role_required("admin")
def export_treks():

    treks=Trek.query.all()

    output="Name,Location,Difficulty\n"

    for t in treks:

        output += f"{t.name},{t.location},{t.difficulty}\n"


    return Response(
        output,
        mimetype="text/csv",
        headers={
        "Content-Disposition":
        "attachment;filename=treks.csv"
        }
    )

@export_bp.get("/bookings")
@role_required("admin")
def export_bookings():

    bookings = Booking.query.all()

    output = "Booking ID,Trekker,Trek,Date,Status\n"

    for b in bookings:

        trekker_name = (
            b.user.name
            if b.user
            else "Unknown"
        )

        trek_name = (
            b.trek.name
            if b.trek
            else "Unknown"
        )

        output += (
            f"{b.id},"
            f"{trekker_name},"
            f"{trek_name},"
            f"{b.booking_date},"
            f"{b.status}\n"
        )


    return Response(
        output,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
            "attachment;filename=bookings.csv"
        }
    )