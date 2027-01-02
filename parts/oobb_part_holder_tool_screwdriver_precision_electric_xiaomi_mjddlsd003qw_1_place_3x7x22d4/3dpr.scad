$fn = 50;

difference() {
	union() {
		translate(v = [0, 0, -1]) {
			hull() {
				translate(v = [-17.0, 47.0, 0]) {
					cylinder(h = 11.2, r = 5);
				}
				translate(v = [17.0, 47.0, 0]) {
					cylinder(h = 11.2, r = 5);
				}
				translate(v = [-17.0, -47.0, 0]) {
					cylinder(h = 11.2, r = 5);
				}
				translate(v = [17.0, -47.0, 0]) {
					cylinder(h = 11.2, r = 5);
				}
			}
		}
	}
	union() {
		translate(v = [-15.0, -45.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [-15.0, -30.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [-15.0, -15.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [-15.0, 0.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [-15.0, 15.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [-15.0, 30.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [-15.0, 45.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [0.0, -45.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [15.0, -45.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [15.0, -30.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [15.0, -15.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [15.0, 0.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [15.0, 15.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [15.0, 30.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [15.0, 45.0, -2]) {
			cylinder(h = 13.2, r = 3.25);
		}
		translate(v = [-15.0, -37.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [-15.0, -22.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [-15.0, -7.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [-15.0, 7.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [-15.0, 22.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [-15.0, 37.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [-7.5, -45.0, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [7.5, -45.0, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [15.0, -37.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [15.0, -22.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [15.0, -7.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [15.0, 7.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [15.0, 22.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [15.0, 37.5, -2]) {
			cylinder(h = 13.2, r = 1.8);
		}
		translate(v = [0.0, -27.5, 10.2]) {
			rotate(a = [-90, 0, 0]) {
				cylinder(h = 82, r = 9.2);
			}
		}
	}
}
