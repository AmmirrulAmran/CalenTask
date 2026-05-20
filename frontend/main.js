

    let selectedCell = null;
    function selectDate(day){
        if(selectedCell) selectedCell.classList.remove('selected');
        selectedCell = event.currentTarget;
        selectDate.classList.add('selected');

        const date = new Date({{ year }}, {{ month}} -1, day);
        const formatted = date.toISOString().split('T')[0];
        document.getElementById('selectedDate').value = formatted;

    }
