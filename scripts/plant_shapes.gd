extends RefCounted
## Where a click meets a large module: first its whole yard up to YARD metres, then these boxes, each [size, middle on the ground] in metres from
## the middle of the plot. Worked out from the height of the far model, so that a click beside a tower still reaches what stands behind it.
const YARD:=2.4
const BODIES:={
	"electrolyser_g1":[[Vector3(12.,6.5,3.),Vector2(0.,2.5)],[Vector3(1.,5.5,18.),Vector2(-2.5,0.)],[Vector3(1.,5.5,18.),Vector2(5.5,0.)],[Vector3(4.,4.,2.),Vector2(3.,5.)]],
	"electrolyser_g2":[[Vector3(4.,9.5,4.),Vector2(-4.,-5.)],[Vector3(1.,6.5,18.),Vector2(1.5,0.)],[Vector3(3.,5.,11.),Vector2(4.5,-3.5)],[Vector3(8.,7.5,2.),Vector2(-2.,2.)],[Vector3(1.,6.5,18.),Vector2(-2.5,0.)],[Vector3(3.,4.,11.),Vector2(-4.5,3.5)]],
	"electrolyser_g3":[[Vector3(5.,10.,13.),Vector2(-0.5,1.5)],[Vector3(12.,5.5,10.),Vector2(0.,-3.)],[Vector3(4.,12.5,5.),Vector2(-4.,-5.5)],[Vector3(4.,4.5,7.),Vector2(-4.,5.5)],[Vector3(6.,5.,1.),Vector2(3.,-8.5)]],
	"granulator_g1":[[Vector3(12.,5.,4.),Vector2(0.,5.)],[Vector3(4.,6.5,4.),Vector2(6.,-4.)],[Vector3(1.,7.,13.),Vector2(-7.5,-0.5)],[Vector3(3.,6.,5.),Vector2(-6.5,-3.5)],[Vector3(2.,9.5,2.),Vector2(4.,-1.)],[Vector3(8.,3.5,3.),Vector2(0.,-6.5)]],
	"granulator_g2":[[Vector3(16.,6.5,14.),Vector2(0.,1.)],[Vector3(6.,12.5,10.),Vector2(4.,-1.)],[Vector3(5.,10.5,8.),Vector2(-5.5,1.)],[Vector3(2.,16.5,2.),Vector2(-8.,-7.)],[Vector3(8.,10.,4.),Vector2(5.,-4.)],[Vector3(4.,12.,3.),Vector2(-4.,2.5)]],
	"granulator_g3":[[Vector3(15.,7.5,14.),Vector2(-0.5,1.)],[Vector3(8.,18.5,4.),Vector2(4.,1.)],[Vector3(7.,13.,4.),Vector2(5.5,-4.)],[Vector3(5.,13.,7.),Vector2(-5.5,1.5)],[Vector3(2.,20.5,2.),Vector2(-8.,-7.)],[Vector3(4.,18.,6.),Vector2(3.,1.)]],
	"settling_tank_g1":[[Vector3(17.,3.5,24.),Vector2(-0.5,0.)],[Vector3(4.,5.,13.),Vector2(-8.,0.5)],[Vector3(4.,6.,4.),Vector2(8.,-11.)],[Vector3(9.,5.5,2.),Vector2(4.5,5.)],[Vector3(9.,5.5,2.),Vector2(-2.5,3.)],[Vector3(4.,6.5,2.),Vector2(-8.,-12.)]],
	"settling_tank_g2":[[Vector3(18.,4.,24.),Vector2(-1.,0.)],[Vector3(4.,9.,4.),Vector2(8.,-11.)],[Vector3(3.,10.5,4.),Vector2(-8.5,-5.)],[Vector3(4.,6.,9.),Vector2(-8.,1.5)],[Vector3(9.,5.5,4.),Vector2(-1.5,-8.)],[Vector3(12.,5.5,3.),Vector2(3.,4.5)]],
	"compressor_g2":[[Vector3(9.,13.,7.),Vector2(-1.5,-5.5)],[Vector3(10.,7.,10.),Vector2(0.,-3.)],[Vector3(12.,10.,4.),Vector2(0.,-6.)],[Vector3(4.,5.5,3.),Vector2(0.,3.5)],[Vector3(10.,7.5,2.),Vector2(0.,1.)],[Vector3(7.,4.,2.),Vector2(-0.5,4.)]],
	"compressor_g3":[[Vector3(9.,15.,7.),Vector2(-1.5,-5.5)],[Vector3(10.,7.5,12.),Vector2(0.,-3.)],[Vector3(12.,10.5,4.),Vector2(0.,-6.)],[Vector3(7.,5.5,2.),Vector2(0.5,4.)],[Vector3(1.,4.,6.),Vector2(4.5,6.)]],
	"compressor_g4":[[Vector3(9.,17.,7.),Vector2(-1.5,-5.5)],[Vector3(11.,7.5,13.),Vector2(0.5,-2.5)],[Vector3(12.,11.,5.),Vector2(0.,-6.5)],[Vector3(7.,5.5,1.),Vector2(0.5,4.5)]],
	"condenser_g2":[[Vector3(11.,7.,15.),Vector2(-0.5,1.5)],[Vector3(3.,11.5,14.),Vector2(-1.5,1.)],[Vector3(2.,12.,5.),Vector2(4.,-4.5)],[Vector3(5.,8.5,14.),Vector2(-1.5,2.)],[Vector3(4.,10.5,3.),Vector2(4.,-3.5)],[Vector3(2.,10.5,1.),Vector2(-2.,-6.5)]],
	"condenser_g3":[[Vector3(11.,10.,17.),Vector2(0.5,0.5)],[Vector3(5.,16.5,5.),Vector2(3.5,-6.5)],[Vector3(1.,7.5,13.),Vector2(-5.5,2.5)],[Vector3(2.,11.5,13.),Vector2(-3.,2.5)],[Vector3(2.,11.5,13.),Vector2(3.,2.5)],[Vector3(3.,17.5,3.),Vector2(3.5,-6.5)]],
	"drawing_extrusion":[[Vector3(6.,6.,9.),Vector2(5.,0.5)],[Vector3(1.,5.5,9.),Vector2(-4.5,0.5)],[Vector3(3.,7.,6.),Vector2(5.5,2.)],[Vector3(2.,7.,1.),Vector2(-7.,1.5)],[Vector3(3.,8.5,2.),Vector2(5.5,3.)],[Vector3(5.,6.5,5.),Vector2(5.5,-0.5)]],
	"drawing_extrusion_g2":[[Vector3(6.,10.5,7.),Vector2(5.,0.5)],[Vector3(7.,5.,7.),Vector2(-0.5,-1.5)],[Vector3(2.,16.5,4.),Vector2(6.,3.)],[Vector3(4.,15.,2.),Vector2(6.,3.)],[Vector3(3.,7.,2.),Vector2(0.5,-4.)],[Vector3(3.,4.5,2.),Vector2(-6.5,-1.)]],
	"drawing_extrusion_g3":[[Vector3(15.,8.5,6.),Vector2(0.5,-1.)],[Vector3(4.,17.,7.),Vector2(6.,0.5)],[Vector3(2.,24.,4.),Vector2(6.,3.)],[Vector3(13.,4.,10.),Vector2(0.5,0.)],[Vector3(11.,10.5,2.),Vector2(-1.5,-1.)],[Vector3(4.,22.5,3.),Vector2(6.,2.5)]],
}
