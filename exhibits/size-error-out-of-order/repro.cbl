       IDENTIFICATION DIVISION.
       PROGRAM-ID. SEORDER.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 B PIC 9(3) VALUE 7.
       01 K PIC 9(3) VALUE 0.
       PROCEDURE DIVISION.
           PERFORM P2.
           STOP RUN.
       P1.
           COMPUTE B = B
               ON SIZE ERROR DISPLAY "SIZE ERROR"
           END-COMPUTE.
       P2.
           COMPUTE K = B
               ON SIZE ERROR DISPLAY "SIZE ERROR"
           END-COMPUTE
           DISPLAY "K=" K.
