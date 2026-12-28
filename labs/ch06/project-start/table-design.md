# Table design

From Lab 4, case C. Change anything your own sketch did differently.

## clients

One row stands for one client.

- client_no: the primary key, kept as text so that 0004127 keeps its zeros
- name: must be filled in

## client_emails

One row stands for one address that one client gave.

- client_no: must match a row in clients
- email: must be filled in
- The two together are the primary key, so the same pair is refused twice
