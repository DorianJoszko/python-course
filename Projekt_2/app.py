"""GUI: uruchom poprzez python app.py."""

# Importuje StudioApp z studio.gui — korzystamy z nich w tym module.
from studio.gui import StudioApp

# Ten blok uruchamia się tylko przy bezpośrednim uruchomieniu pliku, nie podczas importu.
if __name__ == '__main__':

    # Uruchamia pętlę zdarzeń — aplikacja czeka na kliknięcia (StudioApp()).
    StudioApp().mainloop()

