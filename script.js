(function(){
	// confirm before deleting
	(function(){
		// confirm before deleting (with slide animation)
		document.addEventListener('click', function(e){
			var t = e.target;
			if(t.matches && t.matches('button.danger')){
				if(!confirm('Delete this todo?')){
					e.preventDefault();
					e.stopPropagation();
					return;
				}
				// animate the list item then allow form to submit shortly after
				var li = t.closest('li');
				if(li){
					li.classList.add('slide-out');
					setTimeout(function(){
						// find enclosing form and submit (if it exists)
						var form = t.closest('form');
						if(form) form.submit();
					}, 220);
					e.preventDefault();
				}
			}
		}, false);

		// focus effect for add input
		var input = document.querySelector('.input-wide');
		if(input){
			input.addEventListener('focus', function(){
				input.style.boxShadow = '0 8px 28px rgba(37,99,235,0.12)';
			});
			input.addEventListener('blur', function(){
				input.style.boxShadow = '';
			});
		}

		// Filters and counts
		var filterBtns = document.querySelectorAll('.filter-btn');
		var todoList = document.getElementById('todo-list');
		var countEl = document.getElementById('todo-count');

		function updateCounts(){
			var items = todoList.querySelectorAll('li');
			var total = 0, done = 0;
			items.forEach(function(li){
				if(li.classList.contains('empty')) return;
				total++;
				if(li.dataset && li.dataset.done === '1') done++;
			});
			var active = total - done;
			if(countEl) countEl.textContent = active + ' active / ' + total + ' total';
		}

		function applyFilter(mode){
			var items = todoList.querySelectorAll('li');
			items.forEach(function(li){
				if(li.classList.contains('empty')) return;
				var isDone = (li.dataset && li.dataset.done === '1');
				if(mode === 'all') li.style.display = '';
				else if(mode === 'active') li.style.display = isDone ? 'none' : '';
				else if(mode === 'done') li.style.display = isDone ? '' : 'none';
			});
		}

		filterBtns.forEach(function(b){
			b.addEventListener('click', function(){
				filterBtns.forEach(function(x){ x.classList.remove('active'); });
				b.classList.add('active');
				applyFilter(b.dataset.filter);
			});
		});

		// wire clear completed to remove completed items via fetch
		var clearBtn = document.getElementById('clear-completed');
		if(clearBtn){
			clearBtn.addEventListener('click', function(){
				var items = Array.from(todoList.querySelectorAll('li')).filter(function(li){
					return li.dataset && li.dataset.done === '1';
				});
				if(items.length === 0) return;
				if(!confirm('Delete ' + items.length + ' completed items?')) return;
				// perform deletions via fetch to each delete endpoint
				items.forEach(function(li){
					var form = li.querySelector('form[action^="/delete/"]');
					if(!form) return;
					var action = form.getAttribute('action');
					// animate then send
					li.classList.add('slide-out');
					fetch(action, {method:'POST'}).then(function(){
						li.remove();
						updateCounts();
					}).catch(function(){
						// ignore errors
					});
				});
			});
		}

		// update data-done attributes after toggles (best-effort: observe DOM)
		var observer = new MutationObserver(function(){ updateCounts(); });
		if(todoList) observer.observe(todoList, {childList:true, subtree:true, attributes:true});
		updateCounts();

	})();

