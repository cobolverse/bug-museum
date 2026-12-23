      *================================================================*
      * SPDX-License-Identifier: MIT                                   *
      * VERDICT -- did this compiler get this program right?           *
      * Every label in the museum is one of its answers.               *
      * Component: lib (project.yaml). Pure: no files, no DISPLAY,     *
      * no CALLs. Contract: specs/implemented/verdict/SPEC.md          *
      *================================================================*
       IDENTIFICATION DIVISION.
       PROGRAM-ID. VERDICT.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  WS-ROW                      PIC 9(2).
       01  WS-COL                      PIC 9(3).
       01  WS-SHORTER                  PIC 9(3).
       LINKAGE SECTION.
       COPY VERDREC.
       PROCEDURE DIVISION USING VERD-REC.
       MAIN-LOGIC.
           PERFORM DECIDE-VERDICT
           GOBACK.

      * Every result is set here or below; nothing is left over from a
      * previous CALL. The order matters: a program that was never
      * built printed nothing, and one that crashed usually lost what
      * it had printed, so neither is judged by its output.
       DECIDE-VERDICT.
           SET VERD-RIGHT TO TRUE
           MOVE 0 TO VERD-LINE
           MOVE 0 TO VERD-COLUMN
           PERFORM CHECK-SIZES
           IF NOT VERD-BAD-INPUT
               EVALUATE TRUE
                   WHEN VERD-COMPILE-RC > 0
                       SET VERD-REFUSED TO TRUE
                   WHEN VERD-TIMED-OUT
                       SET VERD-HUNG TO TRUE
                   WHEN VERD-RUN-RC > 128
                       SET VERD-CRASHED TO TRUE
                   WHEN OTHER
                       PERFORM COMPARE-OUTPUT
                       IF VERD-RIGHT AND VERD-RUN-RC > 0
                           SET VERD-BAD-EXIT TO TRUE
                       END-IF
               END-EVALUATE
           END-IF.

       CHECK-SIZES.
           IF VERD-WANT-LINES > 20 OR VERD-GOT-LINES > 20
               SET VERD-BAD-INPUT TO TRUE
           ELSE
               PERFORM VARYING WS-ROW FROM 1 BY 1
                       UNTIL WS-ROW > VERD-WANT-LINES
                   IF VERD-WANT-LEN(WS-ROW) > 120
                       SET VERD-BAD-INPUT TO TRUE
                   END-IF
               END-PERFORM
               PERFORM VARYING WS-ROW FROM 1 BY 1
                       UNTIL WS-ROW > VERD-GOT-LINES
                   IF VERD-GOT-LEN(WS-ROW) > 120
                       SET VERD-BAD-INPUT TO TRUE
                   END-IF
               END-PERFORM
           END-IF.

      * Line by line. A line too many or too few differs at its
      * column 1.
       COMPARE-OUTPUT.
           PERFORM VARYING WS-ROW FROM 1 BY 1
                   UNTIL VERD-WRONG
                   OR (WS-ROW > VERD-WANT-LINES
                       AND WS-ROW > VERD-GOT-LINES)
               IF WS-ROW > VERD-WANT-LINES OR WS-ROW > VERD-GOT-LINES
                   MOVE 1 TO WS-COL
                   PERFORM NOTE-DIFFERENCE
               ELSE
                   PERFORM COMPARE-LINE
               END-IF
           END-PERFORM.

      * COBOL's own comparison pads the shorter side with spaces, so
      * "AB" = "AB   ". Trailing spaces are part of what a program
      * prints, so compare characters, then lengths. After the loop
      * WS-COL is one past the shorter line, where they part.
       COMPARE-LINE.
           MOVE VERD-WANT-LEN(WS-ROW) TO WS-SHORTER
           IF VERD-GOT-LEN(WS-ROW) < WS-SHORTER
               MOVE VERD-GOT-LEN(WS-ROW) TO WS-SHORTER
           END-IF
           PERFORM VARYING WS-COL FROM 1 BY 1
                   UNTIL WS-COL > WS-SHORTER OR VERD-WRONG
               IF VERD-WANT-TEXT(WS-ROW)(WS-COL:1)
                       NOT = VERD-GOT-TEXT(WS-ROW)(WS-COL:1)
                   PERFORM NOTE-DIFFERENCE
               END-IF
           END-PERFORM
           IF NOT VERD-WRONG
                   AND VERD-WANT-LEN(WS-ROW) NOT = VERD-GOT-LEN(WS-ROW)
               PERFORM NOTE-DIFFERENCE
           END-IF.

       NOTE-DIFFERENCE.
           SET VERD-WRONG TO TRUE
           MOVE WS-ROW TO VERD-LINE
           MOVE WS-COL TO VERD-COLUMN.
