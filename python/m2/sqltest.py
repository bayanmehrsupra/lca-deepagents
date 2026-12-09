import json
import sqlite3
import uuid
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "chinook.db"

def query_chinook(sql: str) -> str:
    """Execute a read-only SQL query against the Chinook database. Returns a JSON-encoded string."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cursor = conn.execute(sql)
        rows = [dict(row) for row in cursor.fetchall()]
        return json.dumps(rows)
    finally:
        conn.close()

# Best selling artist
result = query_chinook("""SELECT a.ArtistId, a.Name, SUM(il.Quantity) as TotalQuantitySold
FROM Artist a JOIN Album al ON a.ArtistId = al.ArtistId
JOIN Track t ON al.AlbumId = t.AlbumId
JOIN InvoiceLine il ON t.TrackId = il.TrackId
GROUP BY a.ArtistId, a.Name
ORDER BY TotalQuantitySold DESC LIMIT 1""")

artist = json.loads(result)[0]["Name"]
print(artist)

# Country with most purchases of artist's work
result = query_chinook(f"""SELECT c.Country, SUM(il.Quantity) as TotalQuantitySold
FROM Customer c JOIN Invoice i ON c.CustomerId = i.CustomerId
JOIN InvoiceLine il ON i.InvoiceId = il.InvoiceId
JOIN Track t ON il.TrackId = t.TrackId
JOIN Album al ON t.AlbumId = al.AlbumId
JOIN Artist a ON al.ArtistId = a.ArtistId
WHERE a.Name = '{artist}'
GROUP BY c.Country
ORDER BY TotalQuantitySold DESC LIMIT 1""")
answer = (json.loads(result)[0]["Country"], json.loads(result)[0]["TotalQuantitySold"])
print(answer)