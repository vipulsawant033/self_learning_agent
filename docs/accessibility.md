# Using the dashboard with a keyboard

Press Tab at the top of either page to reveal the skip link. The link moves focus to the main content. Use Tab and Shift+Tab to move between controls, Enter or Space to activate buttons, and Escape to close a dialog.

The weekly date buttons announce the full date and selected state. The simulation range control announces the current day. The Play button exposes its pressed state while the timeline is running. The accuracy chart has a text description and uses a dashed line for the baseline.

After a task action, focus returns to the task when it remains on the dashboard. If logging completes the task, focus moves to the Task progress heading. Forecast feedback is announced through the status message.

## Verification

The Phase 18 checks used Chrome with temporary synthetic data at widths of 320, 375, 768 and 1280 pixels. They covered skip navigation, date selection, dialog names and Escape, feedback focus, chat attachment labels and simulation playback and range controls.

The Python suite checks unique page IDs, main landmarks, skip links and dialog labels. These checks cover the listed interactions. A full screen-reader and accessibility conformance audit remains outstanding.
