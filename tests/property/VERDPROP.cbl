      *================================================================*
      * SPDX-License-Identifier: MIT                                   *
      * VERDPROP -- property-based tests for VERDICT.                  *
      * Random output of 0-20 lines, then the invariants:              *
      *   P1  output equal to itself is RIGHT               TC-VER-P1  *
      *   P2  change one character: WRONG at that line and             *
      *       column, whichever side it is on               TC-VER-P2  *
      *   P3  cut a line short: WRONG one past its new end  TC-VER-P3  *
      *   P4  a refusal, a hang or a crash is that, whatever           *
      *       the output                                    TC-VER-P4  *
      * PROP_SEED (env) picks the run; PROP_CASES the count. Every     *
      * failure prints the seed and the case, so it can be replayed.   *
      * The generator is a plain LCG, not FUNCTION RANDOM: the same    *
      * seed gives the same cases on every compiler.                   *
      *================================================================*
       IDENTIFICATION DIVISION.
       PROGRAM-ID. VERDPROP.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       COPY VERDREC.
       01  WS-SEED-TXT                 PIC X(9).
       01  WS-SEED                     PIC 9(9) VALUE 0.
       01  WS-CASES-TXT                PIC X(6).
       01  WS-CASES                    PIC 9(6) VALUE 0.
       01  WS-CASE                     PIC 9(6) VALUE 0.
       01  WS-FAILS                    PIC 9(6) VALUE 0.
       01  WS-STATE                    PIC 9(20).
       01  WS-QUOT                     PIC 9(20).
       01  WS-BELOW                    PIC 9(7).
       01  WS-PICK                     PIC 9(7).
       01  WS-I                        PIC 9(4).
       01  WS-J                        PIC 9(4).
       01  WS-ROW                      PIC 9(4).
       01  WS-COL                      PIC 9(4).
       01  WS-PROPERTY                 PIC XX.
       01  WS-WANT-STATUS              PIC X(2).
       01  WS-WANT-LINE                PIC 9(2).
       01  WS-WANT-COLUMN              PIC 9(3).
       01  WS-CHARS                    PIC X(32) VALUE
           "ABCDEFGHIJKLMNOPQ 0123456789 +-.".
       PROCEDURE DIVISION.
       MAIN-LOGIC.
           ACCEPT WS-SEED-TXT FROM ENVIRONMENT "PROP_SEED"
           IF WS-SEED-TXT NOT = SPACES
               MOVE FUNCTION NUMVAL(WS-SEED-TXT) TO WS-SEED
           ELSE
               MOVE 20261221 TO WS-SEED
           END-IF
           ACCEPT WS-CASES-TXT FROM ENVIRONMENT "PROP_CASES"
           IF WS-CASES-TXT NOT = SPACES
               MOVE FUNCTION NUMVAL(WS-CASES-TXT) TO WS-CASES
           ELSE
               MOVE 5000 TO WS-CASES
           END-IF
           MOVE WS-SEED TO WS-STATE
           PERFORM RUN-CASE
               VARYING WS-CASE FROM 1 BY 1 UNTIL WS-CASE > WS-CASES
           IF WS-FAILS > 0
               DISPLAY "PROPERTIES FAILED: " WS-FAILS " of " WS-CASES
                   " cases, PROP_SEED=" WS-SEED
               MOVE 1 TO RETURN-CODE
           ELSE
               DISPLAY "PROPERTIES OK: " WS-CASES
                   " cases, PROP_SEED=" WS-SEED
               MOVE 0 TO RETURN-CODE
           END-IF
           STOP RUN.

       RUN-CASE.
           PERFORM MAKE-OUTPUT
           PERFORM CHECK-P1
           IF VERD-WANT-LINES > 0
               PERFORM CHECK-P2
               PERFORM CHECK-P3
           END-IF
           PERFORM CHECK-P4.

      * The same random text on both sides; lines of 1 to 12
      * characters, one in eight of them the full 120.
       MAKE-OUTPUT.
           INITIALIZE VERD-REC
           MOVE 21 TO WS-BELOW
           PERFORM PICK-BELOW
           MOVE WS-PICK TO VERD-WANT-LINES
           PERFORM VARYING WS-I FROM 1 BY 1
                   UNTIL WS-I > VERD-WANT-LINES
               MOVE 8 TO WS-BELOW
               PERFORM PICK-BELOW
               IF WS-PICK = 0
                   MOVE 120 TO VERD-WANT-LEN(WS-I)
               ELSE
                   MOVE 12 TO WS-BELOW
                   PERFORM PICK-BELOW
                   COMPUTE VERD-WANT-LEN(WS-I) = WS-PICK + 1
               END-IF
               PERFORM VARYING WS-J FROM 1 BY 1
                       UNTIL WS-J > VERD-WANT-LEN(WS-I)
                   MOVE 32 TO WS-BELOW
                   PERFORM PICK-BELOW
                   MOVE WS-CHARS(WS-PICK + 1:1)
                       TO VERD-WANT-TEXT(WS-I)(WS-J:1)
               END-PERFORM
           END-PERFORM
           PERFORM COPY-OUTPUT.

       COPY-OUTPUT.
           MOVE VERD-WANT-LINES TO VERD-GOT-LINES
           PERFORM VARYING WS-I FROM 1 BY 1
                   UNTIL WS-I > VERD-WANT-LINES
               MOVE VERD-WANT(WS-I) TO VERD-GOT(WS-I)
           END-PERFORM.

       CHECK-P1.
           MOVE "P1" TO WS-PROPERTY
           MOVE "00" TO WS-WANT-STATUS
           MOVE 0 TO WS-WANT-LINE
           MOVE 0 TO WS-WANT-COLUMN
           PERFORM EXPECT-VERDICT.

       CHECK-P2.
           MOVE "P2" TO WS-PROPERTY
           PERFORM PICK-PLACE
           MOVE "01" TO WS-WANT-STATUS
           MOVE WS-ROW TO WS-WANT-LINE
           MOVE WS-COL TO WS-WANT-COLUMN
           MOVE "#" TO VERD-GOT-TEXT(WS-ROW)(WS-COL:1)
           PERFORM EXPECT-VERDICT
           PERFORM COPY-OUTPUT
           MOVE "#" TO VERD-WANT-TEXT(WS-ROW)(WS-COL:1)
           PERFORM EXPECT-VERDICT
           MOVE VERD-GOT-TEXT(WS-ROW) TO VERD-WANT-TEXT(WS-ROW).

       CHECK-P3.
           MOVE "P3" TO WS-PROPERTY
           PERFORM PICK-PLACE
           MOVE "01" TO WS-WANT-STATUS
           MOVE WS-ROW TO WS-WANT-LINE
           MOVE WS-COL TO WS-WANT-COLUMN
           COMPUTE VERD-GOT-LEN(WS-ROW) = WS-COL - 1
           PERFORM EXPECT-VERDICT
           PERFORM COPY-OUTPUT.

       CHECK-P4.
           MOVE "P4" TO WS-PROPERTY
           MOVE 0 TO WS-WANT-LINE
           MOVE 0 TO WS-WANT-COLUMN
           MOVE 127 TO WS-BELOW
           PERFORM PICK-BELOW
           COMPUTE VERD-RUN-RC = 129 + WS-PICK
           MOVE "02" TO WS-WANT-STATUS
           PERFORM EXPECT-VERDICT
           SET VERD-TIMED-OUT TO TRUE
           MOVE "04" TO WS-WANT-STATUS
           PERFORM EXPECT-VERDICT
           MOVE 255 TO WS-BELOW
           PERFORM PICK-BELOW
           COMPUTE VERD-COMPILE-RC = WS-PICK + 1
           MOVE "03" TO WS-WANT-STATUS
           PERFORM EXPECT-VERDICT.

      * A random character of a random line: WS-ROW, WS-COL.
       PICK-PLACE.
           MOVE VERD-WANT-LINES TO WS-BELOW
           PERFORM PICK-BELOW
           COMPUTE WS-ROW = WS-PICK + 1
           MOVE VERD-WANT-LEN(WS-ROW) TO WS-BELOW
           PERFORM PICK-BELOW
           COMPUTE WS-COL = WS-PICK + 1.

       EXPECT-VERDICT.
           CALL "VERDICT" USING VERD-REC
           IF VERD-STATUS NOT = WS-WANT-STATUS
                   OR VERD-LINE NOT = WS-WANT-LINE
                   OR VERD-COLUMN NOT = WS-WANT-COLUMN
               PERFORM REPORT-FAILURE
           END-IF.

      * WS-PICK = a number from 0 to WS-BELOW - 1. The LCG is glibc's
      * TYPE_0 rand(): state = (state * 1103515245 + 12345) mod 2**31.
       PICK-BELOW.
           COMPUTE WS-STATE = WS-STATE * 1103515245 + 12345
           DIVIDE WS-STATE BY 2147483648 GIVING WS-QUOT
               REMAINDER WS-STATE
           COMPUTE WS-QUOT = WS-STATE * WS-BELOW
           DIVIDE WS-QUOT BY 2147483648 GIVING WS-PICK.

       REPORT-FAILURE.
           ADD 1 TO WS-FAILS
           IF WS-FAILS <= 10
               DISPLAY "FAIL " WS-PROPERTY " case " WS-CASE
                   " status " VERD-STATUS " (want " WS-WANT-STATUS
                   ") at " VERD-LINE "," VERD-COLUMN
                   " (want " WS-WANT-LINE "," WS-WANT-COLUMN
                   ") PROP_SEED=" WS-SEED
           END-IF.
