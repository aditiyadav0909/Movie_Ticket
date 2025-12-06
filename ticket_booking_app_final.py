from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.uix.gridlayout import GridLayout
from kivy.uix.togglebutton import ToggleButton
from kivy.uix.scrollview import ScrollView
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

import datetime

# Movie list with details
movies = {
    'RRR': {'genre': 'Action', 'rating': '8.0', 'price': 300},
    'Pushpa': {'genre': 'Drama', 'rating': '7.5', 'price': 250},
    'KGF Chapter 2': {'genre': 'Action', 'rating': '8.6', 'price': 350},
    'Dangal': {'genre': 'Drama', 'rating': '8.0', 'price': 200},
    'Baahubali': {'genre': 'Action', 'rating': '8.1', 'price': 300},
    'Chennai Express': {'genre': 'Comedy', 'rating': '6.0', 'price': 220},
    'Barfi!': {'genre': 'Romance', 'rating': '8.1', 'price': 280},
    'Zindagi Na Milegi Dobara': {'genre': 'Drama', 'rating': '8.1', 'price': 270},
    'Queen': {'genre': 'Comedy', 'rating': '8.2', 'price': 260},
    'Andhadhun': {'genre': 'Thriller', 'rating': '8.3', 'price': 290},
    'Gully Boy': {'genre': 'Drama', 'rating': '8.2', 'price': 280},
    'Dil Chahta Hai': {'genre': 'Comedy', 'rating': '8.1', 'price': 250},
    'Kabir Singh': {'genre': 'Romance', 'rating': '7.1', 'price': 300},
    'Uri: The Surgical Strike': {'genre': 'Action', 'rating': '8.0', 'price': 320},
    'Tumbbad': {'genre': 'Horror', 'rating': '8.2', 'price': 290},
    'Article 15': {'genre': 'Drama', 'rating': '8.2', 'price': 270},
    'Stree': {'genre': 'Horror-Comedy', 'rating': '7.6', 'price': 240},
    'Piku': {'genre': 'Drama', 'rating': '7.6', 'price': 250},
    'Bajrangi Bhaijaan': {'genre': 'Drama', 'rating': '8.0', 'price': 320},
    'Lagaan': {'genre': 'Drama', 'rating': '8.1', 'price': 300}
}

# Time slots
time_slots = ['10:00', '13:00', '16:00', '19:00']

# Theaters with different seating arrangements
theaters = {
    'Andheri': {'seats': 100, 'cols': 10},
    'Borivali': {'seats': 120, 'cols': 12},
    'Juhu': {'seats': 80, 'cols': 8},
}

class TicketBookingApp(App):
    def build(self):
        self.title = "Movie Ticket Booking System"
        self.main_layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        self.seats = 0
        self.selected_seats = []
        self.person_details = []

        self.show_movie_selection()
        return self.main_layout

    def show_movie_selection(self):
        self.clear_layout()

        # Movie Selection
        self.movie_spinner = Spinner(
            text='Select Movie',
            values=list(movies.keys()),
            size_hint=(1, 0.1)
        )
        self.main_layout.add_widget(self.movie_spinner)

        # Theater (Locality) Selection
        self.theater_spinner = Spinner(
            text='Select Theater',
            values=list(theaters.keys()),
            size_hint=(1, 0.1)
        )
        self.main_layout.add_widget(self.theater_spinner)

        # Number of Seats Input
        self.seats_input = TextInput(hint_text='Number of Seats', size_hint=(1, 0.1), font_size=14, multiline=False)
        self.main_layout.add_widget(self.seats_input)

        # Next Button
        next_button = Button(text='Next', size_hint=(1, 0.1))
        next_button.bind(on_press=self.select_seat_type)
        self.main_layout.add_widget(next_button)

    def select_seat_type(self, instance):
        self.clear_layout()
        try:
            self.seats = int(self.seats_input.text.strip())
            if self.seats <= 0:
                raise ValueError
        except ValueError:
            self.show_popup("Input Error", "Please enter a valid number of seats.")
            return

        theater_name = self.theater_spinner.text
        if theater_name not in theaters:
            self.show_popup("Input Error", "Please select a valid theater.")
            return

        # Get the seating arrangement based on the selected theater
        theater = theaters[theater_name]
        total_seats = theater['seats']
        cols = theater['cols']

        # Create grid layout for seats
        self.selected_seats = []
        self.seat_grid = GridLayout(cols=cols, spacing=10, size_hint_y=None)
        self.seat_grid.bind(minimum_height=self.seat_grid.setter('height'))

        # Add entrance and exit labels
        entrance_label = Label(text="ENTRANCE", size_hint=(1, 0.1), font_size=16, color=(0, 1, 0, 1))
        self.main_layout.add_widget(entrance_label)

        # ScrollView for seat grid
        scroll_view = ScrollView(size_hint=(1, 0.6))
        
        for i in range(1, total_seats + 1):
            seat_btn = ToggleButton(
                text=f'Seat {i}',
                group='seats',
                size_hint=(None, None),
                size=(40, 40)
            )
            seat_btn.bind(on_press=self.select_seat)
            self.seat_grid.add_widget(seat_btn)

        scroll_view.add_widget(self.seat_grid)
        self.main_layout.add_widget(scroll_view)

        # Add exit and stair labels
        exit_label = Label(text="EXIT", size_hint=(1, 0.1), font_size=16, color=(1, 0, 0, 1))
        self.main_layout.add_widget(exit_label)

        stair_label = Label(text="STAIRS", size_hint=(1, 0.1), font_size=16, color=(0, 0, 1, 1))
        self.main_layout.add_widget(stair_label)

        # Next Button
        next_button = Button(text='Next', size_hint=(1, 0.1))
        next_button.bind(on_press=self.collect_person_details)
        self.main_layout.add_widget(next_button)

    def select_seat(self, instance):
        if instance.state == 'down':
            self.selected_seats.append(instance.text)
        else:
            self.selected_seats.remove(instance.text)
        print(f'Selected Seats: {self.selected_seats}')  # For debugging

    def collect_person_details(self, instance):
        if len(self.selected_seats) != self.seats:
            self.show_popup("Input Error", f"Please select exactly {self.seats} seats.")
            return

        self.clear_layout()
        self.person_details = []

        for i in range(self.seats):
            person_box = BoxLayout(orientation='horizontal', size_hint=(1, 0.1), spacing=10)
            name_input = TextInput(hint_text=f'Name {i+1}', size_hint=(0.4, 1), font_size=12, multiline=False)
            age_input = TextInput(hint_text=f'Age {i+1}', size_hint=(0.4, 1), font_size=12, multiline=False)
            person_box.add_widget(name_input)
            person_box.add_widget(age_input)
            self.main_layout.add_widget(person_box)
            self.person_details.append((name_input, age_input))

        # Time Slot Selection
        self.time_spinner = Spinner(
            text='Select Show Time',
            values=time_slots,
            size_hint=(1, 0.1)
        )
        self.main_layout.add_widget(self.time_spinner)

        # Book Ticket Button
        book_button = Button(text='Book Ticket', size_hint=(1, 0.1))
        book_button.bind(on_press=self.book_ticket)
        self.main_layout.add_widget(book_button)

    def book_ticket(self, instance):
        movie_title = self.movie_spinner.text
        movie_details = movies.get(movie_title, {})
        show_time = self.time_spinner.text.strip()
        theater_name = self.theater_spinner.text

        # Validate inputs
        if not show_time:
            self.show_popup("Input Error", "Please select a show time.")
            return
        if len(self.selected_seats) != self.seats:
            self.show_popup("Input Error", "Please select exactly the number of seats you specified.")
            return

        # Collect seat types (example: all seats are Regular for simplicity)
        seat_types = ['Regular'] * self.seats

        # Collect person details and generate tickets
        total_amount = 0
        tickets = []

        for i, (name_input, age_input) in enumerate(self.person_details):
            name = name_input.text.strip()
            age = age_input.text.strip()
            if not name:
                self.show_popup("Input Error", "Please enter all names.")
                return
            if not age.isdigit() or int(age) <= 0:
                self.show_popup("Input Error", "Age must be a positive integer.")
                return

            seat_type = seat_types[i]
            ticket_price = movie_details.get('price', 0)
            total_amount += ticket_price

            tickets.append(f"""
            ----------------------------------------
                         MOVIE TICKET
            ----------------------------------------
            Movie: {movie_title}
            Genre: {movie_details.get('genre', 'Unknown Genre')}
            Rating: {movie_details.get('rating', 'N/A')}
            Name: {name}
            Age: {age}
            Seat: {self.selected_seats[i]}
            Seat Type: {seat_type}
            Show Time: {show_time}
            Theater: {theater_name}
            Date: {datetime.datetime.now().strftime('%Y-%m-%d')}
            Payment: ₹{ticket_price}
            ----------------------------------------
            Thank you for booking with us!
            ----------------------------------------
            """)

        self.save_tickets_as_pdf(tickets, total_amount)
        self.show_popup("Tickets", f"Total Bill: ₹{total_amount}")

    def save_tickets_as_pdf(self, tickets, total_amount):
        filename = f"D:\\Aditi\\BSc-IT\\SY-Sem-3\\Movie_Tickets_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        c = canvas.Canvas(filename, pagesize=letter)
        width, height = letter

        y = height - 50
        
        for ticket in tickets:
            text_object = c.beginText(50, y)
            text_object.setFont("Helvetica", 10)
            for line in ticket.splitlines():
                text_object.textLine(line)
            c.drawText(text_object)
            y -= 140  # Adjust y position for next ticket

        c.drawString(50, y, f"Total Bill: ₹{total_amount}")
        c.save()

        self.show_popup("PDF Saved", f"Tickets have been saved to {filename}")
        

    def show_popup(self, title, message):
        popup = Popup(title=title, content=Label(text=message), size_hint=(0.8, 0.3))
        popup.open()

    def clear_layout(self):
        for widget in self.main_layout.children[:]:
            self.main_layout.remove_widget(widget)


if __name__ == '__main__':
    TicketBookingApp().run()