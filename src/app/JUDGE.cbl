      *================================================================*
      * SPDX-License-Identifier: MIT                                   *
      * JUDGE -- the museum's judge, on the command line.              *
      * Component: app (project.yaml). Reads one trial on stdin, a     *
      * fact per line, and writes the verdict on stdout:               *
      *   C 0            the compiler's exit status                    *
      *   R 139          the program's exit status                     *
      *   T              it ran too long and was stopped               *
      *   W|K=+00007|    a line it should print, between bars          *
      *   G|K=+00000|    a line it printed                             *
      * prints  WRONG 1 8  (line 1, column 8).                         *
      * Contract: specs/implemented/judge-cli/SPEC.md                  *
      *================================================================*
       IDENTIFICATION DIVISION.
       PROGRAM-ID. JUDGE.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT IN-FILE ASSIGN TO KEYBOARD
               ORGANIZATION IS LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD  IN-FILE.
       01  IN-REC                      PIC X(200).
       WORKING-STORAGE SECTION.
       COPY VERDREC.
       01  WS-EOF                      PIC X VALUE "N".
           88  AT-EOF                      VALUE "Y".
       01  WS-PROBLEM                  PIC X(40) VALUE SPACES.
       01  WS-RECORDS                  PIC 9(6) VALUE 0.
       01  WS-LEN                      PIC 9(3).
       01  WS-NUMBER                   PIC 9(3).
       01  WS-WANT                     PIC 9(3) VALUE 0.
       01  WS-GOT                      PIC 9(3) VALUE 0.
       01  WS-LINE-SHOWN               PIC Z9.
       01  WS-COLUMN-SHOWN             PIC ZZ9.
       PROCEDURE DIVISION.
       MAIN-LOGIC.
           INITIALIZE VERD-REC
           OPEN INPUT IN-FILE
           PERFORM READ-FACT
           PERFORM UNTIL AT-EOF OR WS-PROBLEM NOT = SPACES
               PERFORM TAKE-FACT
               PERFORM READ-FACT
           END-PERFORM
           CLOSE IN-FILE
           IF WS-PROBLEM = SPACES AND WS-RECORDS = 0
               MOVE "nothing to judge" TO WS-PROBLEM
           END-IF
           IF WS-PROBLEM = SPACES
               PERFORM GIVE-VERDICT
           END-IF
           IF WS-PROBLEM NOT = SPACES
               DISPLAY "museum-judge: line " WS-RECORDS ": "
                   FUNCTION TRIM(WS-PROBLEM) UPON SYSERR
               MOVE 2 TO RETURN-CODE
           ELSE
               MOVE 0 TO RETURN-CODE
           END-IF
           STOP RUN.

       READ-FACT.
           READ IN-FILE
               AT END SET AT-EOF TO TRUE
               NOT AT END ADD 1 TO WS-RECORDS
           END-READ.

       TAKE-FACT.
           EVALUATE TRUE
               WHEN IN-REC(1:2) = "C "
                   PERFORM READ-NUMBER
                   MOVE WS-NUMBER TO VERD-COMPILE-RC
               WHEN IN-REC(1:2) = "R "
                   PERFORM READ-NUMBER
                   MOVE WS-NUMBER TO VERD-RUN-RC
               WHEN IN-REC = "T"
                   SET VERD-TIMED-OUT TO TRUE
               WHEN IN-REC(1:2) = "W|"
                   PERFORM MEASURE-TEXT
                   ADD 1 TO WS-WANT
                   IF WS-WANT > 20
                       MOVE "over 20 W lines" TO WS-PROBLEM
                   END-IF
                   IF WS-PROBLEM = SPACES
                       MOVE WS-WANT TO VERD-WANT-LINES
                       MOVE WS-LEN TO VERD-WANT-LEN(WS-WANT)
                       IF WS-LEN > 0
                           MOVE IN-REC(3:WS-LEN)
                               TO VERD-WANT-TEXT(WS-WANT)
                       END-IF
                   END-IF
               WHEN IN-REC(1:2) = "G|"
                   PERFORM MEASURE-TEXT
                   ADD 1 TO WS-GOT
                   IF WS-GOT > 20
                       MOVE "over 20 G lines" TO WS-PROBLEM
                   END-IF
                   IF WS-PROBLEM = SPACES
                       MOVE WS-GOT TO VERD-GOT-LINES
                       MOVE WS-LEN TO VERD-GOT-LEN(WS-GOT)
                       IF WS-LEN > 0
                           MOVE IN-REC(3:WS-LEN)
                               TO VERD-GOT-TEXT(WS-GOT)
                       END-IF
                   END-IF
               WHEN OTHER
                   MOVE "not a C, R, T, W or G line" TO WS-PROBLEM
           END-EVALUATE.

       READ-NUMBER.
           IF FUNCTION TEST-NUMVAL(IN-REC(3:8)) NOT = 0
                   OR IN-REC(3:8) = SPACES
               MOVE "a status must be a number" TO WS-PROBLEM
               MOVE 0 TO WS-NUMBER
           ELSE
               IF FUNCTION NUMVAL(IN-REC(3:8)) < 0
                       OR FUNCTION NUMVAL(IN-REC(3:8)) > 255
                   MOVE "a status is 0 to 255" TO WS-PROBLEM
                   MOVE 0 TO WS-NUMBER
               ELSE
                   MOVE FUNCTION NUMVAL(IN-REC(3:8)) TO WS-NUMBER
               END-IF
           END-IF.

      * The text runs from column 3 to the last bar. The bars keep its
      * trailing spaces, which a line sequential file would drop.
       MEASURE-TEXT.
           MOVE FUNCTION LENGTH(FUNCTION TRIM(IN-REC TRAILING))
               TO WS-LEN
           IF WS-LEN < 3 OR IN-REC(WS-LEN:1) NOT = "|"
               MOVE "the text must end with a bar" TO WS-PROBLEM
               MOVE 0 TO WS-LEN
           ELSE
               SUBTRACT 3 FROM WS-LEN
               IF WS-LEN > 120
                   MOVE "text over 120 characters" TO WS-PROBLEM
               END-IF
           END-IF.

       GIVE-VERDICT.
           CALL "VERDICT" USING VERD-REC
           EVALUATE TRUE
               WHEN VERD-RIGHT
                   DISPLAY "RIGHT"
               WHEN VERD-WRONG
                   MOVE VERD-LINE TO WS-LINE-SHOWN
                   MOVE VERD-COLUMN TO WS-COLUMN-SHOWN
                   DISPLAY "WRONG " FUNCTION TRIM(WS-LINE-SHOWN) " "
                       FUNCTION TRIM(WS-COLUMN-SHOWN)
               WHEN VERD-CRASHED
                   DISPLAY "CRASHED"
               WHEN VERD-REFUSED
                   DISPLAY "REFUSED"
               WHEN VERD-HUNG
                   DISPLAY "HUNG"
               WHEN VERD-BAD-EXIT
                   DISPLAY "BAD-EXIT"
               WHEN OTHER
                   MOVE "the trial does not fit" TO WS-PROBLEM
           END-EVALUATE.
