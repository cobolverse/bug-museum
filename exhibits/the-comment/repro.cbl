       IDENTIFICATION DIVISION.
       PROGRAM-ID. STAR.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 A PIC 9(4) VALUE 3.
       01 R PIC 9(4) VALUE 0.
       PROCEDURE DIVISION.
           COMPUTE R = A + 1
               * A.
           DISPLAY R.
           STOP RUN.
