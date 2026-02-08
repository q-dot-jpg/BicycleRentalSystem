

(Created for coursework submission)





Creator: F434178

Welcome to my bicycle rental management system!

**Note:**  Sometimes Jupyter Notebook says 'cannot display widgets' - 
this is not an error with my code, the software is just buggy. PLEASE close 
and open the file and then restart the kernal and run if this happens. 
Thank you! 

I think my database, bikeSearch, bikeRent, and bikeReturn modules all
work well and to specification. Please do the test cases for bikeRent 
before bikeReturn. My jupyter notebook file works well. My bikeSearch 
module I could not spend as much time on as the rest. My algorithm is 
not the best. I tried to make a plot but it didn't work. Please input 
a high budget when testing.

I have many lines in my files because I have lots of small functions, 
meaning I had to write lots of docstrings. I chose to write 
many small functions rather than larger ones for someone else/ me in the future 
be able to follow it better.

I put all of my text files seperately in a folder called 'Data'.

My database file is very long. If i was allowed i would have split it into:
 - 'processCsv' - to read, import, clean, and normalise the CSV data
 - 'database' - purely for the functions which interact with the database
 - 'sqlQueries' - to make the SQL queries global variables and have them all
    in one place.
I have seperated these out with comments.

I decided to normalise rental_rate into two columns - 'daily_rental_rate'
and 'weekly_rental_rate'. This was because the data would be messy with
both types in one column with the rate being both per week and day. Bike
ID would also no longer be unique which would cause problems in all further
code.

When cleaning the data before i put it into my database I chose to drop the 
whole record in 'Rental_History' if the dates were not valid, or if member
ID was not valid. This was for data integrity purposes, if i left the 
record in, but just made the cell value 'null', it could have caused future
processing issues. I would also have to remove the 'NOT NULL' initialisation
of these columns in the table which are important to keep them filled out in 
the future.

I chose to make a new table apart from what was prescribed for normalisation
purposes - called 'Damage_History'. This has its own ID which auto increments,
but also has a 'Transaction_ID' column which references a column of the same 
name in 'Rental_History'. This is because if i stored these details straight
in the rental history table there would be many null values for bikes which 
were not damaged. It would also help for future analysis and be easier to
query.


