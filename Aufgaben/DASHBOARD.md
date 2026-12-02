# Aufgaben-Dashboard

> Diese Seite füllt sich selbst aus den Dateien in `Aufgaben/`.
> Voraussetzung: das **Tasks**-Plugin ist installiert — siehe `LIESMICH.md`.
> Abhaken kannst du direkt hier; der Haken landet in der Ursprungsdatei.

## 🔴 Überfällig

```tasks
not done
path includes Aufgaben/
path does not include LIESMICH
due before today
sort by due
```

## 📌 Heute und die nächsten 7 Tage

```tasks
not done
path includes Aufgaben/
path does not include LIESMICH
due after yesterday
due before in 8 days
sort by due
```

## 💶 Zahlungen

```tasks
not done
path includes Aufgaben/
path does not include LIESMICH
tags include #zahlung
sort by due
```

## 🎤 Booking

```tasks
not done
path includes Aufgaben/
path does not include LIESMICH
tags include #booking
sort by due
```

## ⏳ Wiedervorlagen

```tasks
not done
path includes Aufgaben/
path does not include LIESMICH
tags include #wiedervorlage
sort by due
```

## 📅 Alles Offene nach Datum

```tasks
not done
path includes Aufgaben/
path does not include LIESMICH
has due date
sort by due
limit 200
```

---

*`path includes Aufgaben/` sorgt dafür, dass nur echte Aufgaben gezählt werden — im Hub gibt es
auch anderswo Markdown-Checkboxen (Wissensbasis, Reports), die hier nichts zu suchen haben.*
