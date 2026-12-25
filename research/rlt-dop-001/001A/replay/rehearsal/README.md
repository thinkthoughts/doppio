# Rehearsal logs

`rehearsal-1.log` is the first full set. It showed two faults, both fixed: a process left for a few seconds blocked an immediate resume (case 8b), and a refusal ended as "unfinished" (case 5). Its case 7 finished inside the window, so the time limit was tested again. `rehearsal-2.log` is the set after the fixes. In these two, every result is marked REHEARSAL: upstream's scripts were replaced by stand-ins.

`time-window.log` is the same kind of run, stopped by the end of its window. `real-setup-and-resume.log` uses upstream's real files, with the preflight's size limits lowered in a test copy.
