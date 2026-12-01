var scrollEventsList = 'mousewheel DOMMouseScroll touchstart touchend touchmove';

$(function() {
	'use scrict';

	remark.highlighter.engine.registerLanguage('γλώσσα', glossa);
	remark.highlighter.engine.registerLanguage('αλγόριθμος', algorithmos);

	var slideshow = remark.create({
		sourceUrl: 'presentation.md',
	//	ratio: '16:9',
		highlightLanguage: 'γλώσσα',
		highlightLines: true,
		highlightStyle: 'vs'
	});

	addTeacherToolbar();

	setTimeout(function() {
		makeSlideLinksToOpenToNewTab();
		makeSlideNumbersLinkToContents(slideshow);
	}, 1000);

	slideshow.on('showSlide', function (slide) {
		setTimeout(function() {
			$current_slide = $('.remark-visible');

			drawFlowcharts($current_slide);

			renderMath($current_slide);

			buildContentsList(slideshow, $current_slide);


			manageLongCodeBlocks($current_slide);

		}, 100);
	});

	registerServiceWorker();

});

// Μικρή μπάρα καθηγητή (πάνω στη μέση): παράθυρο προβολέα, σημειώσεις, πλήρης οθόνη.
// Δεν εμφανίζεται στο παράθυρο του προβολέα (clone), που ανοίγει με window.opener.
function addTeacherToolbar() {
	if (window.opener) { return; }

	var buttons = [
		{
			key: 'c', icon: '🖥️', text: 'Παράθυρο προβολέα',
			title: 'Ανοίγει δεύτερο παράθυρο για τον προβολέα (ή για μοίρασμα οθόνης).\nΣύρε το στον προβολέα και πάτα F για πλήρη οθόνη.\nΑλλάζει διαφάνεια μαζί με αυτό το παράθυρο.'
		},
		{
			key: 'p', icon: '📝', text: 'Σημειώσεις',
			title: 'Εμφανίζει/κρύβει τις σημειώσεις καθηγητή σε αυτό το παράθυρο.\nΧρησιμοποίησέ το αφού ανοίξεις το «Παράθυρο προβολέα», ώστε οι μαθητές να βλέπουν μόνο τη διαφάνεια.'
		},
		{
			key: 'f', icon: '⛶', text: '',
			title: 'Πλήρης οθόνη'
		}
	];

	var html = '<div class="teacher-toolbar">';
	buttons.forEach(function (b) {
		html += '<button type="button" data-key="' + b.key + '" title="' + b.title + '">' +
			'<span class="icon">' + b.icon + '</span>' +
			(b.text ? '<span class="label">' + b.text + '</span>' : '') +
			'</button>';
	});
	html += '</div>';
	$('body').append(html);

	// Ο χειρισμός γίνεται στο document, γιατί το remark ξαναχτίζει το περιεχόμενο της σελίδας.
	$(document).on('click', '.teacher-toolbar button', function (event) {
		event.preventDefault();
		event.stopPropagation();
		this.blur();
		pressRemarkKey($(this).attr('data-key'));
	});
}

// Στέλνει στο remark το πλήκτρο συντόμευσης (ίδιο αποτέλεσμα με το πάτημα του πλήκτρου).
// Το API του remark 0.14 (π.χ. createClone) δεν λειτουργεί σωστά, ενώ τα πλήκτρα ναι.
function pressRemarkKey(key) {
	var code = key.charCodeAt(0);
	var event = document.createEvent('Event');
	event.initEvent('keypress', true, true);
	event.which = code;
	event.keyCode = code;
	event.charCode = code;
	document.dispatchEvent(event);
}

// Μαθηματικές εκφράσεις: <span class="tex">\dfrac{α}{β}</span> (σύνταξη LaTeX, με KaTeX)
function renderMath($slide) {
	if (typeof katex === 'undefined') { return; }
	$slide.find('.tex:not(.tex-done)').each(function () {
		katex.render(this.textContent, this, { throwOnError: false, displayMode: false });
		$(this).addClass('tex-done');
	});
}

function makeSlideLinksToOpenToNewTab() {
	$('.remark-slides-area a').each(function () {
		var $this = $(this);
		$this.attr('target', '_blank');
	});
}

function makeSlideNumbersLinkToContents(slideshow) {
	$('.remark-slide-number').on('click', function (event) {
		event.preventDefault();
		slideshow.gotoSlide(2);
	});
}

function drawFlowcharts($slide) {
	$slide.find('.remark-code.flowchart:not(:has(>svg))').each(function () {
		var $this = $(this);
		var html = $this.html();
		var code = html;

		// Remove markup from Remark.js
		code = code.replace(/<\/div>/ig, '\n');
		code = code.replace(/<\/?[^>]+>/ig, '');
		code = code.replace(/&lt;/ig, '<');
		code = code.replace(/&gt;/ig, '>');

		var diagram = flowchart.parse(code);

		// Clear flowchart markup first
		$this.html('');

		// Then draw flowchart
		diagram.drawSVG($this.get(0));
		$this.hide();

		// Set dimensions
		setTimeout(function () {
			$this.find('svg').attr('width', '100%');
			$this.find('svg').attr('height', '98%');
			$this.show();
		}, 100);
	});
}

function buildContentsList(slideshow, $slide) {
	var $contents_list = $slide.find('.contents');

	if ($contents_list.length === 1 && $contents_list.find('> ul').length === 0) {
		var $list = $('<ul>');

		$contents_list.append($list);

		var chapters = [];
		$('.remark-slides-area h2[id]').each(function (index) {
		//	if (index < 2) { return; }
			var $this = $(this);
			var text = $this.text();
			var match = $this.attr('id').match(/^(\d+)-(\d+)(-(\d+))?/);
			if (!match) {
				return;
			}
			var chapter = match[0];
			if (chapters.length > 0 && chapters[chapters.length - 1] === chapter) {
				return;
			}
			chapters.push(chapter);
			var $slide = $this.closest('.remark-slide-container');
			$list.append('<li><a href="#" data-index="' + ($slide.index() + 1) + '">' + text + '</a></li>');
		});

		$('a[data-index]').on('click', function (event) {
			event.preventDefault();
			slideshow.gotoSlide($(this).data('index'));
		});

		$contents_list.on(scrollEventsList, function (event) {
			event.stopPropagation();
		});

		$contents_list.find('a').on(scrollEventsList, function (event) {
			event.stopPropagation();
		});
	}
}

function manageLongCodeBlocks($slide) {
	$slide.find('.remark-code').each(function () {
		var $this = $(this)
		var el = $this[0];
		var ratio = el.clientHeight / el.scrollHeight;

		// Lower font-size on code blocks that have a small overflow ratio
		// so that the scrollbar will go away
		if (ratio >= 0.8) {
			var size = 1;
			while (ratio < 1) {
				size -= 0.01;
				$this.css('font-size', size + 'em');
				ratio = el.clientHeight / el.scrollHeight;
				console.log(ratio);
			}
		// On code blocks that have a larger overflow ratio
		// add a full-screnn icon
		}
		else if ($this.find('.expand-icon').length === 0) {
			$this.css({ position: 'relative' });
			$icon = $('<span class="expand-icon"/>');
			$this.append($icon);
			$icon.on('click', function () {
				var $this = $(this);
				var $code = $this.closest('.remark-code');
				if ($code.hasClass('expanded')) {
					$code.removeClass('expanded');
					$code.css({ position: 'relative' });
				}
				else {
					$code.addClass('expanded');
					$code.css({ position: 'absolute' });
				}
			});
		}

		// Prevent scrolling on overflowing code elements
		var hasHorizontalScrollbar = el.scrollWidth > el.clientWidth;
		var hasVerticalScrollbar = el.scrollHeight > el.clientHeight;

		if (hasHorizontalScrollbar || hasVerticalScrollbar) {
			$this.on(scrollEventsList, function (event) {
				event.stopPropagation();
			});
		}
	});
}

function registerServiceWorker() {
	if ('serviceWorker' in navigator) {
		// Όταν ενεργοποιηθεί νέα έκδοση της παρουσίασης, ανανεώνουμε μία φορά τη σελίδα,
		// ώστε να εμφανιστεί το νέο περιεχόμενο (και όχι το παλιό από την cache).
		if (navigator.serviceWorker.controller) {
			var reloaded = false;
			navigator.serviceWorker.addEventListener('controllerchange', function () {
				if (reloaded) { return; }
				reloaded = true;
				window.location.reload();
			});
		}
		console.log('CLIENT: service worker registration in progress.');
		navigator.serviceWorker
			.register('./service-worker.js')
			.then(function () {
				console.log('CLIENT: service worker registration complete.');
			}, function () {
				console.log('CLIENT: service worker registration failure.');
			});
	}
	else {
		console.log('CLIENT: service worker is not supported.');
	}
}
