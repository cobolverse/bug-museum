       IDENTIFICATION DIVISION.
       PROGRAM-ID. POW63.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 X PIC S9(20) VALUE 0.
       PROCEDURE DIVISION.
           COMPUTE X = 2 ** 63
           DISPLAY X
           COMPUTE X = 2 ** 64
           DISPLAY X
           STOP RUN.
