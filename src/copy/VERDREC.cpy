      *================================================================*
      * SPDX-License-Identifier: MIT                                   *
      * VERDREC -- the call interface of VERDICT.                      *
      * Say how a compiler and the program it built ended, what the    *
      * program should print and what it printed, then                 *
      * CALL "VERDICT" USING VERD-REC and read VERD-STATUS.            *
      * Contract: specs/implemented/verdict/SPEC.md                    *
      *================================================================*
       01  VERD-REC.
      *    The compiler's exit status; 0 is a program built.
           05  VERD-COMPILE-RC         PIC 9(3).
      *    The program's exit status; 128 + N is death by signal N.
           05  VERD-RUN-RC             PIC 9(3).
      *    Whether the program was stopped for running too long.
           05  VERD-TIMEOUT            PIC X.
               88  VERD-TIMED-OUT          VALUE "Y".
      *    What the program should print, a line per entry.
           05  VERD-WANT-LINES         PIC 9(2).
           05  VERD-WANT               OCCURS 20 TIMES.
               10  VERD-WANT-LEN       PIC 9(3).
               10  VERD-WANT-TEXT      PIC X(120).
      *    What it printed.
           05  VERD-GOT-LINES          PIC 9(2).
           05  VERD-GOT                OCCURS 20 TIMES.
               10  VERD-GOT-LEN        PIC 9(3).
               10  VERD-GOT-TEXT       PIC X(120).
      *    Out: the verdict.
           05  VERD-STATUS             PIC X(2).
      *        Ran, printed exactly the right thing, exit status 0.
               88  VERD-RIGHT              VALUE "00".
      *        Ran, and printed something else. Nothing said so.
               88  VERD-WRONG              VALUE "01".
      *        Died by a signal (SIGSEGV, SIGABRT).
               88  VERD-CRASHED            VALUE "02".
      *        The compiler would not build the program.
               88  VERD-REFUSED            VALUE "03".
      *        Never finished.
               88  VERD-HUNG               VALUE "04".
      *        Printed the right thing, then a non-zero exit status.
               88  VERD-BAD-EXIT           VALUE "05".
      *        More than 20 lines, or a line over 120 characters.
               88  VERD-BAD-INPUT          VALUE "90".
      *    Out (VERD-WRONG): where the two first differ, from 1.
           05  VERD-LINE               PIC 9(2).
           05  VERD-COLUMN             PIC 9(3).
