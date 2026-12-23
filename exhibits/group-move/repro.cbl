       IDENTIFICATION DIVISION.
       PROGRAM-ID. GRPMOVE.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 D1.
          05 A1 PIC X.
          05 B1 PIC 9 VALUE 1.
       01 D2.
          05 A2 PIC X.
          05 B2 PIC 9 VALUE 0.
       PROCEDURE DIVISION.
           MOVE D1 TO D2
           DISPLAY B2
           STOP RUN.
