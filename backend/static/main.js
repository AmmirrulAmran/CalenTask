let selectedCell = null;

function selectDate(day) {
    if (selectedCell) selectedCell.classList.remove('selected');
    selectedCell = event.currentTarget;
    selectedCell.classList.add('selected');

    // year and month come from the global variables set in template.html
    const date = new Date(year, month - 1, day);
    const formatted = date.toISOString().split('T')[0];
    document.getElementById('selectedDate').value = formatted;
}