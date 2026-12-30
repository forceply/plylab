# PlyLab independently authored public Scid Tcl interface; command shape is
# established by scripts/adversarial-scid-oracle.tcl and MIT ForcePly ScidVault
# scripts/conformance/oracle.tcl. Separate official executable only.
proc progressCallBack {args} {return}
proc run {} {
    global argv
    lassign $argv mode format infile outfile
    if {$format ni {SCID4 SCID5}} {error "unsupported format"}
    if {$mode eq "create"} {
        set src [sc_base open PGN $infile]
        set dst [sc_base create $format $outfile]
        sc_base copygames $src dbfilter $dst
        puts [sc_base numGames $dst]
        sc_base close $dst
        sc_base close $src
    } elseif {$mode eq "export"} {
        set db [sc_base open $format $infile]
        set n [sc_base numGames $db]
        set f [open $outfile w]
        fconfigure $f -encoding utf-8 -translation lf
        for {set i 1} {$i <= $n} {incr i} {
            sc_game load $i
            puts $f [sc_game pgn -tags 1 -comments 1 -variations 1 -symbols 0 -markCodes 0 -width 99999]
            puts $f ""
        }
        close $f
        sc_base close $db
        puts $n
    } else {error "unsupported mode"}
}
if {[catch {run} err opts]} {
    puts stderr [dict get $opts -errorinfo]
    exit 1
}
exit 0
