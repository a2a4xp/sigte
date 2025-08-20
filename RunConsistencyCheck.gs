/**
 * @file RunConsistencyCheck.gs
 * @description Temporary script to run data consistency check.
 */

function checkConsistency() {
  try {
    const report = SheetService.verifySystemDataConsistency();
    Logger.log(JSON.stringify(report, null, 2));
    return report;
  } catch (e) {
    Logger.log(`Error running consistency check: ${e.message}`);
    return { success: false, message: e.message };
  }
}
