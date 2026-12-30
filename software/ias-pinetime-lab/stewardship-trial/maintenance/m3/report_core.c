/* Synthetic stand-in only. No persistence, scheduling, recipients or transport.
 * A compiled immutable source of report decisions for the template experiment.
 */
#include <stdio.h>
#include <string.h>

int main(int argc, char **argv) {
    const char *mode = argc == 2 ? argv[1] : "normal";
    const char *identity_json = "\"SIMULATED-NODE-A\"";
    unsigned events = 3;
    if (argc > 2) return 2;
    if (strcmp(mode, "missing") == 0) identity_json = "null";
    else if (strcmp(mode, "escape") == 0)
        identity_json = "\"<script>alert(\\\"mock\\\")</script> & 'fixture'\"";
    else if (strcmp(mode, "no-evidence") == 0) events = 0;
    else if (strcmp(mode, "normal") != 0) return 2;
    const char *status = events ? "OBSERVATION_PRESENT" : "NO_EVIDENCE";
    printf("{\"schema_version\":1,\"test_label\":\"TEST ONLY\","
           "\"status\":\"%s\","
           "\"warning\":\"SYNTHETIC DATA - NOT A REAL IAS REPORT\","
           "\"identity\":%s,\"sample_count\":%u,"
           "\"delivery\":\"offline_capture_only\","
           "\"schedule\":\"manual_preview_only\",\"recipients\":[]}\n",
           status, identity_json, events);
    return 0;
}
