# Attendance percentage calculator

- This is a web-based per-semester attendance calculator. The primary requirement is to maintain the number of leaves taken for every student. Every semester is 60 days.

- At any point during the 60 days of the semester, a student must be able to login and update/check how many days they have taken off and what percentage of attendance they have for the given period. They should also be able to know how many more days they can take off during the semester. Minimum attendance for the semester is 75% (show in red if this is going to be case)

- At signup, get the name/username + password.

- At login, show a calendar and give the ability to mark leaves for the semester (and give the ability to mark start and end date - enforce that the total number of working days is 60 - also give the ability to mark "rainy" holidays which are also considered public holidays). It should also know the current date (IST). It should also know national Indian holidays and Tamil Nadu state holidays so that these are excluded from the semester working days count.

- Given that leaves are marked show the attendance statistics (attendance percentage to date, and how many more leaves I can take)

# Techical considerations

- This will be hosted a web service on an Oracle server.
