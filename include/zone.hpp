#include <array>
#include <vector>
#include <limits>
#include <cstdint>
#include <iostream>
#include <sstream>

#include "bound.hpp"

#ifndef TIMEDREL_ZONE_HPP
#define TIMEDREL_ZONE_HPP

/**
 * BUG: Didn't canonicalize() rationals converted from strings
 * TODO: Use pybind11 to type cast from Fraction instead
 **/

namespace timedrel {

template <class T>
class zone {

template<typename T1>
friend std::ostream& operator<<(std::ostream &os, const zone<T1>&);

public:

    typedef T              value_type;
    typedef bound<T>       bound_type;
    typedef lower_bound<T> lower_bound_type;
    typedef upper_bound<T> upper_bound_type;

    typedef zone<T>        zone_type;
    typedef zone<T>        type;

private:

    lower_bound_type bmin, emin, dmin;
    upper_bound_type bmax, emax, dmax;

    // zone(const zone&) = default;
    
    /*
     *  The constructor is private. use `make` to construct a zone.
     */
    zone(const lower_bound_type& bmin1, const upper_bound_type& bmax1,const lower_bound_type& emin1,const upper_bound_type& emax1, const lower_bound_type& dmin1, const upper_bound_type& dmax1): 
            bmin(bmin1),
            bmax(bmax1),
            emin(emin1),
            emax(emax1),
            dmin(dmin1),
            dmax(dmax1) {}

public:

    static T infinity(){
        return bound_type::infinity();
    }
    static const auto zero = bound_type::zero;

    bool operator==(const zone_type& other) const {
        return get_bmin() == other.get_bmin() and 
               get_bmax() == other.get_bmax() and 
               get_emin() == other.get_emin() and 
               get_emax() == other.get_emax() and 
               get_dmin() == other.get_dmin() and
               get_dmax() == other.get_dmax();
    }

    /*
     *  Constructs a zone with normalized bounds.  
     *  This is a canonical form if the zone is not empty. 
     */
    static zone_type make(const lower_bound_type& bmin, const upper_bound_type& bmax,const lower_bound_type& emin,const upper_bound_type& emax, const lower_bound_type& dmin, const upper_bound_type& dmax){

        return zone_type(
            lower_bound_type::intersection(
                bmin, 
                lower_bound_type::add(emin, dmax)),

            upper_bound_type::intersection(
                bmax, 
                upper_bound_type::add(emax, dmin)),

            lower_bound_type::intersection(
                emin, 
                lower_bound_type::add(bmin, dmin)),

            upper_bound_type::intersection(
                emax, 
                upper_bound_type::add(bmax, dmax)),

            lower_bound_type::intersection(
                dmin, 
                lower_bound_type::add(emin, bmax)),

            upper_bound_type::intersection(
                dmax, 
                upper_bound_type::add(emax, bmin))

        );

    }

    static zone_type make(const std::array<T, 6>& values, const std::array<bool, 6>& signs){
        return make(
            lower_bound_type(values[0], signs[0]),
            upper_bound_type(values[1], signs[1]),
            lower_bound_type(values[2], signs[2]),
            upper_bound_type(values[3], signs[3]),
            lower_bound_type(values[4], signs[4]),
            upper_bound_type(values[5], signs[5])
        );
    }

    static zone_type make_from(const std::array<T, 6>& values, const std::array<bool, 6>& signs){
        return make(values, signs);
    }

    static zone_type make(const std::array<T, 6>& values){
        return make(values, {1,0,0,1,0,1});
    }

    static zone_type make_from_period(value_type begin, value_type end){
        return make({begin, end, begin, end, 0, end-begin});
    }

    static zone_type make_from_period_rise_anchor(value_type begin, value_type end){
        return make({begin, begin, begin, end, 0, end-begin}, {1,1,1,1,0,1});
    }

    static zone_type make_from_period_fall_anchor(value_type begin, value_type end){
        return make({begin, end, end, end, 0, end-begin}, {1,1,1,1,0,1});
    }

    static zone_type make_from_period_both_anchor(value_type begin, value_type end){
        return make({begin, begin, end, end, end-begin, end-begin}, {1,1,1,1,1,1});
    }

    static zone_type universal(){
        return make(
            lower_bound_type::unbounded(), upper_bound_type::unbounded(),
            lower_bound_type::unbounded(), upper_bound_type::unbounded(),
            lower_bound_type::open(0), upper_bound_type::unbounded());
    }

    static zone_type normalize(const zone_type& z){

        return zone_type(
            lower_bound_type::intersection(
                z.get_bmin(), 
                lower_bound_type::add(z.get_emin(), z.get_dmax())),

            upper_bound_type::intersection(
                z.get_bmax(), 
                upper_bound_type::add(z.get_emax(), z.get_dmin())),

            lower_bound_type::intersection(
                z.get_emin(), 
                lower_bound_type::add(z.get_bmin(), z.get_dmin())),

            upper_bound_type::intersection(
                z.get_emax(), 
                upper_bound_type::add(z.get_bmax(), z.get_dmax())),

            lower_bound_type::intersection(
                z.get_dmin(), 
                lower_bound_type::add(z.get_emin(), z.get_bmax())),

            upper_bound_type::intersection(
                z.get_dmax(), 
                upper_bound_type::add(z.get_emax(), z.get_bmin()))

        );

    }

    bool is_nonempty() const {

        return bound_type::is_valid_interval(bmin, bmax) and
               bound_type::is_valid_interval(emin, emax) and
               bound_type::is_valid_interval(dmin, dmax);

    }

    std::string toString() const {
        std::ostringstream ss;
        ss << (*this);
        return ss.str();
    }

    inline lower_bound_type get_bmin() const {return bmin;}
    inline upper_bound_type get_bmax() const {return bmax;}
    inline lower_bound_type get_emin() const {return emin;}
    inline upper_bound_type get_emax() const {return emax;}
    inline lower_bound_type get_dmin() const {return dmin;}
    inline upper_bound_type get_dmax() const {return dmax;}

    static bool includes(
        const zone_type& z1, 
        const zone_type& z2){

        return lower_bound_type::includes(z1.get_bmin(), z2.get_bmin()) and
               upper_bound_type::includes(z1.get_bmax(), z2.get_bmax()) and
               lower_bound_type::includes(z1.get_emin(), z2.get_emin()) and
               upper_bound_type::includes(z1.get_emax(), z2.get_emax()) and
               lower_bound_type::includes(z1.get_dmin(), z2.get_dmin()) and
               upper_bound_type::includes(z1.get_dmax(), z2.get_dmax());
    }

    static zone_type concatenation(const zone_type& z1, const zone_type& z2){

        return make(

            lower_bound_type::intersection(
                z1.get_bmin(),
                lower_bound_type::intersection(
                    lower_bound_type::add(z1.get_emin(), z1.get_dmax()),
                    lower_bound_type::add(z2.get_bmin(), z1.get_dmax())
                    )
            ),

            upper_bound_type::intersection(
                z1.get_bmax(),                
                upper_bound_type::intersection(
                    upper_bound_type::add(z1.get_emax(), z1.get_dmin()),
                    upper_bound_type::add(z2.get_bmax(), z1.get_dmin())
                    )
            ),

            lower_bound_type::intersection(
                z2.get_emin(),                
                lower_bound_type::intersection(
                    lower_bound_type::add(z1.get_emin(), z2.get_dmin()),
                    lower_bound_type::add(z2.get_bmin(), z2.get_dmin())
                    )
            ),

            upper_bound_type::intersection(
                z2.get_emax(),                
                upper_bound_type::intersection(
                    upper_bound_type::add(z1.get_emax(), z2.get_dmax()),
                    upper_bound_type::add(z2.get_bmax(), z2.get_dmax())
                )
            ),

            lower_bound_type::add(z1.get_dmin(), z2.get_dmin()),
            upper_bound_type::add(z1.get_dmax(), z2.get_dmax())
        );

    }

    static zone_type intersection(const zone_type& z1, const zone_type& z2){

        return make(lower_bound_type::intersection(z1.bmin, z2.bmin),
                    upper_bound_type::intersection(z1.bmax, z2.bmax),
                    lower_bound_type::intersection(z1.emin, z2.emin),
                    upper_bound_type::intersection(z1.emax, z2.emax),
                    lower_bound_type::intersection(z1.dmin, z2.dmin),
                    upper_bound_type::intersection(z1.dmax, z2.dmax));

    }


    static zone_type duration_restriction(const zone_type& z, const lower_bound_type& dmin1, const upper_bound_type& dmax1){

        return make(
            z.get_bmin(),
            z.get_bmax(),
            z.get_emin(),
            z.get_emax(),
            lower_bound_type::intersection(z.get_dmin(), dmin1),
            upper_bound_type::intersection(z.get_dmax(), dmax1)
        );

    }

    static zone_type duration_restriction(const zone_type& z, const value_type dmin1, const value_type dmax1){
        return duration_restriction(z, 
            lower_bound_type::open(dmin1), 
            upper_bound_type::closed(dmax1)
        );

    }

    /**
     * TODO: Test
     **/
    static std::pair<lower_bound_type, upper_bound_type> cut_point_set(const zone_type &zres, 
            const zone_type &z1, const zone_type &z2, 
            const std::pair<T,T> &target_period){

        assertm((std::is_same<float, T>::value or
                std::is_same<double, T>::value or 
                std::is_same<mpq_class, T>::value)
                , "Type not supported (only float, double and rationals supported).");
        T t1 = target_period.first;
        T t3 = target_period.second;
        // TODO: Check if (t1,t3) in zres
        auto t1_t3 = timedrel::zone<T>::make({t1,t1,t3,t3,t3-t1,t3-t1},{1,1,1,1,1,1});
        assertm(timedrel::zone<T>::includes(zres, t1_t3), "Point not in the zone!");

        // TODO: This might be violated due to floating point imprecision
        if(std::is_same<mpq_class, T>::value){
            assertm(zres==timedrel::zone<T>::concatenation(z1, z2), "Inconsistency infer seq comp!");    
        }

        // Find upper bound on t2
        auto c2 =    z1.get_emax();
        auto cp1 =   z2.get_bmax();

        auto ubc3 =  z1.get_dmax();
        auto ubt1 =  timedrel::upper_bound<T>(t1, 1);
        auto ubr3 =  timedrel::upper_bound<T>::add(ubc3, ubt1);

        auto ubcp4 = timedrel::upper_bound<T>(-z2.get_dmin().value, 
                     z2.get_dmin().sign);
        auto ubt3 =  timedrel::upper_bound<T>(t3, 1);
        auto ubr4 =  timedrel::upper_bound<T>::add(ubcp4, ubt3);
        
        auto uba =   timedrel::upper_bound<T>::intersection(c2, cp1);
        auto ubb =   timedrel::upper_bound<T>::intersection(ubr3, ubr4);

        auto ubt2 =  timedrel::upper_bound<T>::intersection(uba, ubb);

        // Find lower bound on t2
        auto c5 =    z1.get_emin();
        auto cp6 =   z2.get_bmin();

        auto lbc4 =  z1.get_dmin();
        auto lbt1 =  timedrel::lower_bound<T>(t1, 1);
        auto lbr3 =  timedrel::lower_bound<T>::add(lbc4, lbt1);

        auto lbcp3 = timedrel::lower_bound<T>(-z2.get_dmax().value, 
                     z2.get_dmax().sign);
        auto lbt3 =  timedrel::lower_bound<T>(t3, 1);
        auto lbr4 =  timedrel::lower_bound<T>::add(lbcp3, lbt3);
        
        auto lba =   timedrel::lower_bound<T>::intersection(c5, cp6);
        auto lbb =   timedrel::lower_bound<T>::intersection(lbr3, lbr4);

        auto lbt2  = timedrel::lower_bound<T>::intersection(lba, lbb);

        // Return the lower and upper bounds
        return {lbt2, ubt2};
    }

    /**
     * TODO: Test and support sample_seed
     **/
    static std::pair<std::pair<T,T>, std::pair<T,T>> witnesses_sequential_composition(const zone_type &zres,
        const zone_type &z1, const zone_type &z2,
        const std::pair<T,T> &target_period, double sample_seed){

        auto bound_pair = cut_point_set(zres, z1, z2, target_period);

        // TODO: Support sample_seed to sample in the time interval
        auto sample_cut_point = (bound_pair.first.value + bound_pair.second.value)/2;

        return {
                    {bound_pair.first.value, sample_cut_point},
                    {sample_cut_point, bound_pair.second.value}
               };

    }

    /**
     * TODO: Test
     **/
    std::pair<zone_type, zone_type> zone_witnesses_sequential_composition(
            const zone_type &zres, const zone_type &z1, 
            const zone_type &z2, const zone_type &parent_witness){
        
        assertm(timedrel::zone<T>::includes(zres, parent_witness), "Witness should be included in the zone");

        auto c1 = z1.get_bmax();
        auto c2 = z1.get_emax();
        auto c3 = z1.get_dmax();
        auto c4 = z1.get_dmin();
        auto c5 = z1.get_emin();
        auto c6 = z1.get_bmin();

        auto cp1 = z2.get_bmax();
        auto cp2 = z2.get_emax();
        auto cp3 = z2.get_dmax();
        auto cp4 = z2.get_dmin();
        auto cp5 = z2.get_emin();
        auto cp6 = z2.get_bmin();

        auto d1 = parent_witness.get_bmax();
        auto d2 = parent_witness.get_emax();
        auto d3 = parent_witness.get_dmax();
        auto d4 = parent_witness.get_dmin();
        auto d5 = parent_witness.get_emin();
        auto d6 = parent_witness.get_bmin();

        /**
         * z1 witness
         **/

        auto f1 = timedrel::upper_bound<T>::intersection(
            c1,
            d1,
            timedrel::upper_bound<T>::add(d2,d4),
            timedrel::upper_bound<T>::add(cp2,d4)
            );
        auto f2 = timedrel::upper_bound<T>::intersection(
            c2,
            cp1,
            timedrel::upper_bound<T>::add(cp2,cp4),
            timedrel::upper_bound<T>::add(d2,cp4)
            );
        auto f3 = timedrel::upper_bound<T>::intersection(
            c3,
            timedrel::upper_bound<T>::add(d3,cp4)
            );
        auto f4 = timedrel::lower_bound<T>::intersection(
            c4,
            timedrel::lower_bound<T>::add(d4,cp3)
            );
        auto f5 = timedrel::lower_bound<T>::intersection(
            c5,
            cp6,
            timedrel::lower_bound<T>::add(d5,cp3),
            timedrel::lower_bound<T>::add(cp5,cp3)
            );
        auto f6 = timedrel::lower_bound<T>::intersection(
            c6,
            d6,
            timedrel::lower_bound<T>::add(d5,d3),
            timedrel::lower_bound<T>::add(cp5,d3)
            );

        auto z1_witness = timedrel::zone<T>::make(f6,f1,f5,f2,f4,f3);

        /**
         * z2 witness
         **/

        auto g1 = timedrel::upper_bound<T>::intersection(
            c2,
            cp1,
            timedrel::upper_bound<T>::add(c3,d1),
            timedrel::upper_bound<T>::add(c1,c3)
            );
        auto g2 = timedrel::upper_bound<T>::intersection(
            d2,
            cp2,
            timedrel::upper_bound<T>::add(c1,d3),
            timedrel::upper_bound<T>::add(d1,d3)
            );
        auto g3 = timedrel::upper_bound<T>::intersection(
            cp3,
            timedrel::upper_bound<T>::add(d3,c4)
            );
        auto g4 = timedrel::lower_bound<T>::intersection(
            cp4,
            timedrel::lower_bound<T>::add(d4,c3)
            );
        auto g5 = timedrel::lower_bound<T>::intersection(
            cp5,
            d5,
            timedrel::lower_bound<T>::add(c6,d4),
            timedrel::lower_bound<T>::add(d4,d6)
            );
        auto g6 = timedrel::lower_bound<T>::intersection(
            c5,
            cp6,
            timedrel::lower_bound<T>::add(c4,c6),
            timedrel::lower_bound<T>::add(c4,d6)
            );

        auto z2_witness = timedrel::zone<T>::make(g6,g1,g5,g2,g4,g3);

        return {z1_witness, z2_witness};

    }    

};

/**
 * TODO: Use custom type cast in pybind11 everywhere rational are handled as strings
 * To support rational numbers
 **/
zone<mpq_class> make_rational_zone_from_strings(const std::array<std::string, 6>& values,
        const std::array<bool, 6>& signs){
    std::array<mpq_class, 6> result;

    std::transform(values.begin(), values.end(), result.begin(), [](const std::string& s) {
        mpq_class q(s);
        q.canonicalize();
        return q;
    });

    return zone<mpq_class>::make(result, signs);
}

template <typename T>
inline std::string toString(const zone<T>& z) {
    std::ostringstream ss;
    ss << z;
    return ss.str();
}

} // namespace timedrel


#endif // TIMEDREL_ZONE_HPP
